import paths as paths
import pandas as pd
import numpy as np

for noise_file in sorted(paths.sim_noise_csv.glob("*.csv")):
    site = noise_file.stem[:4]

    n_df = pd.read_csv(noise_file)

    t = n_df["MJD"]

    n_north = n_df["North"]
    n_east = n_df["East"]
    n_up = n_df["Up"]

    tvs_file = f"{paths.tvs_done_dir}/{site}_TVS.csv"

    tvs_df = pd.read_csv(tvs_file)

    tvs_north = tvs_df["N"]
    tvs_east = tvs_df["E"]
    tvs_up = tvs_df["U"]

    #length check
    n_length = len(n_north)
    tvs_length = len(tvs_north)
    if n_length != tvs_length:
        raise ValueError(
            f"Length mismatch: noise={n_length}, tvs={tvs_length}"
        )

    new_north = n_north + tvs_north
    new_east = n_east + tvs_east
    new_up = n_up + tvs_up

    new_df = pd.DataFrame({
        "MJD": t,
        "North": new_north,
        "East": new_east,
        "Up": new_up
    })

    new_df.to_csv(
    paths.tvs_noise_dir / f"{site}.csv",
    index=False
)





