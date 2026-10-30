import paths as paths
import sys
import numpy as np
import hector.simulatenoise as sn
import pandas as pd
import io
import subprocess



tvs_params_df  = pd.read_csv(paths.sim_param_dir/"tvs_params.csv")

num_files = len(tvs_params_df["Site"])

YEAR = 365.25
# Sampling period given to Hector for each harmonic (see notes above).
HARMONIC_DT = {"annual": 1.0, "semiannual": 2.0}
OMEGA = {"annual": 2 * np.pi / YEAR, "semiannual": 4 * np.pi / YEAR}


def create_simulatenoise_ctl_file(name, harmonic, sim_dir):

    fp = open(sim_dir/"simulatenoise.ctl","w")

    fp.write(f"SimulationDir              {sim_dir}/\n")
    fp.write(f"SimulationLabel         {name}\n")

    fp.write("NumberOfSimulations            1\n")
    fp.write("NumberOfPoints           9132\n")
    fp.write(f"SamplingPeriod          {HARMONIC_DT[harmonic]}\n")
    fp.write("NoiseModels           VaryingAnnual\n")
    fp.write("phi_fixed            0.9999\n")
    fp.write("TimeNoiseStart           0\n")
    fp.write("PhysicalUnit              mm\n")
    fp.write("RepeatableNoise          no\n")

    fp.close()

def run_ctl_file(name, harmonic, run_dir):
    create_simulatenoise_ctl_file(name, harmonic, run_dir)
    print(f"Created simulatenoise control files for {name} {harmonic}")
    ctl = run_dir / "simulatenoise.ctl"
    subprocess.run(
    [
        sys.executable,
        "run_simulatenoise.py",
        str(ctl)
    ],
    check=True
    )

site_data = {}

for i in range(num_files):
    name = tvs_params_df["Site"][i]

    a_run_dir = paths.tvs_a_dir/name
    a_run_dir.mkdir(parents=True, exist_ok=True)
    sa_run_dir = paths.tvs_sa_dir/name
    sa_run_dir.mkdir(parents=True, exist_ok=True)

    run_ctl_file(name, "annual", a_run_dir)
    run_ctl_file(name, "semiannual", sa_run_dir)


sites = tvs_params_df["Site"]

for site in sites:

    site_name, direction = site.split("_")

    row = tvs_params_df.loc[tvs_params_df["Site"] == site].iloc[0]

    annual_file_dir = paths.tvs_a_dir/site
    semi_annual_file_dir = paths.tvs_sa_dir/site

    a_mom_file = annual_file_dir / f"{site}_0.mom"
    sa_mom_file = semi_annual_file_dir / f"{site}_0.mom"

    a_file_name = a_mom_file.stem.rsplit("_", 1)[0]
    sa_file_name = sa_mom_file.stem.rsplit("_", 1)[0]

    if a_file_name != sa_file_name:
        raise ValueError(
            f"Annual and Semiannual files do not match: "
            f"{a_file_name} vs {sa_file_name}"
        )

    if a_file_name != site:
        raise ValueError(
            f"Site mismatch: file={a_file_name}, csv={site}"
        )

    a_mom_df = pd.read_csv(
        a_mom_file,
        sep=r"\s+",
        comment="#",
        header=None
    )
    a_tvs_noise = a_mom_df.iloc[:,1]

    sa_mom_df = pd.read_csv(
        sa_mom_file,
        sep=r"\s+",
        comment="#",
        header=None
    )
    sa_tvs_noise = sa_mom_df.iloc[:,1]

    t  = a_mom_df.iloc[:,0]



    A = row["A_annual"]
    B = row["B_annual"]
    C = row["A_semiannual"]
    D = row["B_semiannual"]

    a_sigma = row["sigma_annual"]
    sa_sigma = row["sigma_semiannual"]

    a_unit = a_tvs_noise.values
    sa_unit = sa_tvs_noise.values


    a_varying = a_sigma*a_unit

    a_constant = A * np.cos(OMEGA["annual"] * (t - t[0])) +B * np.sin(OMEGA["annual"]  * (t - t[0]))

    sa_varying = sa_sigma*sa_unit
    
    sa_constant = C * np.cos(OMEGA["semiannual"]  * (t - t[0])) + D* np.sin(OMEGA["semiannual"] * (t - t[0]))
                   
    annual = a_varying + a_constant

    semiannual = sa_varying + sa_constant

    time_variable_seasonals = annual + semiannual

    if site_name not in site_data:
        site_data[site_name] = {
            "MJD": t
        }

    site_data[site_name][direction] = time_variable_seasonals

for site_name, data in site_data.items():

    out_df = pd.DataFrame({
        "MJD": data["MJD"],
        "E": data["E"],
        "N": data["N"],
        "U": data["U"]
    })

    out_df.to_csv(
        paths.tsv_done_dir / f"{site_name}_TVS.csv",
        index=False
    )

    print(
        f"Saved {site_name}_TVS.csv"
    )


