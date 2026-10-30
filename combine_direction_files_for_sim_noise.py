import pathlib as pl
import pandas as pd
import paths as paths

sites = []

for dir in paths.sim_hector_run.iterdir():
    if dir.is_dir():
        site = dir.name[:4]
        sites.append(site)

for site in sites:

    east_file = (
        paths.sim_hector_run /
        f"{site}_East" /
        "simulated_files" /
        f"{site}_East_0.mom"
    )

    north_file = (
        paths.sim_hector_run /
        f"{site}_North" /
        "simulated_files" /
        f"{site}_North_0.mom"
    )

    up_file = (
        paths.sim_hector_run /
        f"{site}_Up" /
        "simulated_files" /
        f"{site}_Up_0.mom"
    )

    east = pd.read_csv(
        east_file,
        sep=r"\s+",
        skiprows=1,
        header=None
    )

    north = pd.read_csv(
        north_file,
        sep=r"\s+",
        skiprows=1,
        header=None
    )

    up = pd.read_csv(
        up_file,
        sep=r"\s+",
        skiprows=1,
        header=None
    )

    combined = pd.DataFrame({
        "MJD": east.iloc[:, 0],
        "North": north.iloc[:, 1],
        "East": east.iloc[:, 1],
        "Up": up.iloc[:, 1]
    })

    outfile = paths.sim_noise_csv / f"{site}_NEU.csv"
    combined.to_csv(outfile, index=False)

    print(f"Created {outfile}")

