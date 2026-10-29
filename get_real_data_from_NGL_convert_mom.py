import os
import requests
import pathlib as pl
import pandas as pd
from datetime import datetime
import re
import paths as paths


def decimal_year_to_mjd(decimal_year):
    year = int(decimal_year)
    frac = decimal_year - year

    start = datetime(year, 1, 1)
    end = datetime(year + 1, 1, 1)

    dt = start + (end - start) * frac

    mjd0 = datetime(1858, 11, 17)

    return (dt - mjd0).total_seconds() / 86400.0


site_list = [
    "KNCB",
    "SPPT",
    "MTCV",
    "TOMP",
    "CNBN",
    "OBRN",
    "LAKS",
    "JAB2",
    "GRO3",
    "ESPA",
    "WTON",
    "TNTR",
    "TID1",
    "NEBO",
    "SCON",
    "SYM1",
    "HERN",
    "8GRD",
    "BKNL",
    "HOB2",
    "LIAW",
    "RAVN",
    "TOW2",
    "WGGA",
    "DODA",
]

#print(site_list.len())

base_url1 = "https://geodesy.unr.edu/gps_timeseries/IGS20/models/IGS20/cleaned/model/"
base_url2 = "https://geodesy.unr.edu/gps_timeseries/IGS20/tenv3/IGS20/"

#https://geodesy.unr.edu/gps_timeseries/IGS20/models/IGS20/original/model/
#https://geodesy.unr.edu/gps_timeseries/IGS20/models/IGS20/original/model/0ALV.modfit


for site in site_list:
    url1 = f"{base_url1}/{site}.modfit"
    outfile1 = os.path.join(paths.modfit_dir, f"{site}.modfit")

    url2 = f"{base_url2}/{site}.tenv3"
    outfile2 = os.path.join(paths.tenv3_dir, f"{site}.tenv3")
    
    try:
        r = requests.get(url1, timeout=30)
        r.raise_for_status()

        with open(outfile1, "wb") as f:
            f.write(r.content)

        print(f"Downloaded {site} modfit")

        r = requests.get(url2, timeout=30)
        r.raise_for_status()

        with open(outfile2, "wb") as f:
            f.write(r.content)

        print(f"Downloaded {site} tenv3")

    except Exception as e:
        print(f"Failed {site}: {e}")


#now we alter the files to be .mom with sampling and offsets
for tenv3_file in sorted(paths.tenv3_dir.glob("*.tenv3")):

    site = tenv3_file.stem

    modfit_file = paths.modfit_dir / f"{site}.modfit"

    print(f"Processing {site}")

    df = pd.read_csv(
        tenv3_file,
        sep=r"\s+",
        header=None,
        skiprows=1
    )

    mjd = df.iloc[:, 3]
    east = df.iloc[:, 8] * 1000.0
    north = df.iloc[:, 10] * 1000.0
    up = df.iloc[:, 12] * 1000.0

    offsets = []

    if modfit_file.exists():

        with open(modfit_file) as f:
            for line in f:

                match = re.match(
                    r"Step:\s+\d+\s+([0-9.]+)",
                    line
                )

                if match:

                    decimal_year = float(match.group(1))
                    offsets.append(
                        decimal_year_to_mjd(decimal_year)
                    )

    components = {
        "0": east,
        "1": north,
        "2": up
    }

    for comp, data in components.items():

        mom_file = paths.master_obs_dir / f"{site}_{comp}.mom"

        with open(mom_file, "w") as f:

            f.write("# sampling period 1\n")

            for offset_mjd in offsets:
                f.write(
                    f"# offset {offset_mjd:.1f}\n"
                )

            for t, x in zip(mjd, data):
                f.write(
                    f"{t:.1f} {x:.6f}\n"
                )

        print(f"Created {mom_file}")

print("Done.")