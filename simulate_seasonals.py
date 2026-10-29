"""
simulate_seasonals.py
=====================

Reproducible ensembles of time-variable annual and semi-annual signals for
synthetic GNSS series, generated with Hector's `simulatenoise`
(VaryingAnnual noise model, Klos et al. 2019, Math. Geosci. 51:53-73).

Model, for each harmonic (annual, semi-annual):

    s(t) = A cos(w t) + B sin(w t)              constant part (mm)
         + da(t) cos(w t) + db(t) sin(w t)      varying part

da and db are AR(1) processes with coefficient phi (per day).  Hector's
"sigma" for VaryingAnnual is the standard deviation of the daily random
step of the varying part, sqrt(sigma_v^2 + sigma_w^2) in Klos et al.'s
notation (their sigma_v and sigma_w are the cosine and sine parts of ONE
harmonic, not the annual and semi-annual signals).

How Hector is used
------------------
* Annual: simulatenoise, NoiseModels VaryingAnnual, SamplingPeriod 1.
* Semi-annual: hector-ts 3.1 has no VaryingSemiAnnual model, so we run
  VaryingAnnual with SamplingPeriod 2.  Hector then puts 182.6 samples in
  each cycle; relabelling the samples as daily gives a semi-annual signal
  with phi still per day.  (Checked numerically against the theoretical
  covariance; see the notes.)
* Each harmonic is simulated once at unit sigma.  Hector's output is
  linear in sigma, so realisation i is scaled by its own sigma afterwards.
  Each realisation index is used once only, so no two realisations share
  random numbers.
* Seeds come from one master seed (numpy SeedSequence) and are passed to
  Hector through seeded_simulatenoise.py.  Same master seed and parameter
  table give identical output.

Note: in hector-ts 3.1.9 the output starts from zero at the first epoch
(TimeNoiseStart has no effect), so the varying amplitude grows from zero.
By default we remove the record-mean of the varying part (least-squares fit
of cos and sin), so that A and B are record-mean amplitudes.  That is the
same convention as Hector estimates on real data.

Usage
-----
    python simulate_seasonals.py params.csv OUTDIR --n-per-row 20 \
        --years 15 --seed 20261026

params.csv columns (one row per parameter set, e.g. per real station):
    label, A_annual, B_annual, sigma_annual,
    A_semiannual, B_semiannual, sigma_semiannual
Amplitudes in mm; sigma in mm per daily step (Hector's VaryingAnnual sigma,
estimated with phi fixed at the same value used here).
"""

import argparse
import csv
import json
import os
import subprocess
import sys
from importlib.metadata import version

import numpy as np
import xarray as xr

HERE = os.path.dirname(os.path.abspath(__file__))
YEAR = 365.25
# Sampling period given to Hector for each harmonic (see notes above).
HARMONIC_DT = {"annual": 1.0, "semiannual": 2.0}
OMEGA = {"annual": 2 * np.pi / YEAR, "semiannual": 4 * np.pi / YEAR}


def run_hector_unit(harmonic, n_sim, n_days, phi, seed, workdir):
    """Run simulatenoise for one harmonic at unit sigma; return (n_sim, n_days)."""
    os.makedirs(workdir, exist_ok=True)
    ctl = os.path.join(workdir, "simulatenoise.ctl")
    with open(ctl, "w") as f:
        f.write(f"SimulationDir       {workdir}/sim\n"
                f"SimulationLabel     {harmonic}\n"
                f"NumberOfSimulations {n_sim}\n"
                f"NumberOfPoints      {n_days}\n"
                f"SamplingPeriod      {HARMONIC_DT[harmonic]}\n"
                f"TimeNoiseStart      0\n"
                f"NoiseModels         VaryingAnnual\n"
                f"phi_fixed           {phi}\n"
                f"PhysicalUnit        mm\n")
    # Hector prompts for the noise amplitude; we give 1.0 (unit sigma).
    subprocess.run([sys.executable, os.path.join(HERE, "seeded_simulatenoise.py"),
                    str(seed), ctl], input="1.0\n", text=True, check=True,
                   cwd=workdir, stdout=subprocess.DEVNULL)
    files = [os.path.join(workdir, "sim", f"{harmonic}_{k}.mom")
             for k in range(n_sim)]
    return np.array([np.loadtxt(p, comments="#", usecols=1) for p in files])


def remove_record_mean(x, t, w):
    """Subtract the least-squares constant cos/sin fit from the varying part."""
    G = np.column_stack([np.cos(w * t), np.sin(w * t)])
    coef, *_ = np.linalg.lstsq(G, x.T, rcond=None)
    return x - (G @ coef).T


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("params_csv")
    p.add_argument("outdir")
    p.add_argument("--n-per-row", type=int, default=10)
    p.add_argument("--years", type=float, default=15.0)
    p.add_argument("--phi", type=float, default=0.9999)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--mjd0", type=float, default=51544.0)
    p.add_argument("--keep-zero-start", action="store_true",
                   help="do not remove the record-mean of the varying part")
    p.add_argument("--write-mom", action="store_true",
                   help="also write one .mom file per realisation")
    a = p.parse_args()

    with open(a.params_csv) as f:
        rows = list(csv.DictReader(f))
    n_real = len(rows) * a.n_per_row
    n_days = int(round(a.years * YEAR))
    t = a.mjd0 + np.arange(n_days, dtype=float)
    row_of = np.repeat(np.arange(len(rows)), a.n_per_row)

    # One child seed per harmonic, derived from the master seed.
    children = np.random.SeedSequence(a.seed).spawn(len(HARMONIC_DT))
    seeds = {h: int(c.generate_state(1)[0]) for h, c in zip(HARMONIC_DT, children)}

    ds = xr.Dataset(coords={"realisation": np.arange(n_real),
                            "time": ("time", t, {"units": "MJD"})})
    total = np.zeros((n_real, n_days))
    for h in HARMONIC_DT:
        unit = run_hector_unit(h, n_real, n_days, a.phi, seeds[h],
                               os.path.join(os.path.abspath(a.outdir), f"hector_{h}"))
        sigma = np.array([float(rows[r][f"sigma_{h}"]) for r in row_of])
        A = np.array([float(rows[r][f"A_{h}"]) for r in row_of])
        B = np.array([float(rows[r][f"B_{h}"]) for r in row_of])
        varying = sigma[:, None] * unit
        if not a.keep_zero_start:
            varying = remove_record_mean(varying, t - t[0], OMEGA[h])
        w = OMEGA[h]
        constant = A[:, None] * np.cos(w * (t - t[0])) + B[:, None] * np.sin(w * (t - t[0]))
        ds[f"varying_{h}"] = (("realisation", "time"), varying, {"units": "mm"})
        ds[f"constant_{h}"] = (("realisation", "time"), constant, {"units": "mm"})
        ds[f"sigma_{h}"] = ("realisation", sigma, {"units": "mm per day"})
        ds[f"A_{h}"] = ("realisation", A, {"units": "mm"})
        ds[f"B_{h}"] = ("realisation", B, {"units": "mm"})
        total += varying + constant
    ds["seasonal"] = (("realisation", "time"), total, {"units": "mm"})
    ds["label"] = ("realisation", np.array([rows[r]["label"] for r in row_of]))

    ds.attrs.update(master_seed=a.seed, hector_seeds=json.dumps(seeds),
                    phi=a.phi, record_mean_removed=int(not a.keep_zero_start),
                    hector_ts_version=version("hector-ts"),
                    numpy_version=np.__version__,
                    note="Phase origin of A, B is the first epoch (time[0]).")
    os.makedirs(a.outdir, exist_ok=True)
    ds.to_netcdf(os.path.join(a.outdir, "seasonal_ensemble.nc"))

    if a.write_mom:
        for i in range(n_real):
            with open(os.path.join(a.outdir, f"seasonal_{i:04d}.mom"), "w") as f:
                f.write("# sampling period 1.0\n")
                np.savetxt(f, np.column_stack([t, total[i]]), fmt="%.4f %.5f")
    print(f"{n_real} realisations x {n_days} days written to {a.outdir}")


if __name__ == "__main__":
    main()
