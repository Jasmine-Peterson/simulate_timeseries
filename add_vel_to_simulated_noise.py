import numpy as np
import pathlib as pl
import pandas as pd
import matplotlib.pyplot as plt
import paths as paths


velocity_param_file = paths.sim_param_dir/"synthetic_velocity_parameters.csv"
seasonal_param_file = paths.sim_param_dir/"synthetic_seasonals_parameters.csv"

velocity_df = pd.read_csv(velocity_param_file)
seasonals_df = pd.read_csv(seasonal_param_file)

for site_file in sorted(paths.tvs_noise_dir.glob("*.csv")):

    site_name = site_file.stem[:4]

    df = pd.read_csv(site_file)

    time = df["MJD"]

    north = df["North"].copy()
    east  = df["East"].copy()
    up    = df["Up"].copy()

    velocity_data = (
        velocity_df[
            velocity_df["Synthetic_Site"] == site_name
        ]
        .iloc[0]
    )

    t_ref = (time - 51544) / 365.25

    north_trend = (
        velocity_data["N_trend"] * t_ref
        + velocity_data["N_bias"]
    )

    east_trend = (
        velocity_data["E_trend"] * t_ref
        + velocity_data["E_bias"]
    )

    up_trend = (
        velocity_data["U_trend"] * t_ref
        + velocity_data["U_bias"]
    )

    new_north = north + north_trend 
    new_east  = east  + east_trend 
    new_up    = up    + up_trend  

    # remove initial value
    new_north = new_north - new_north.iloc[0]
    new_east  = new_east  - new_east.iloc[0]
    new_up    = new_up    - new_up.iloc[0]

    out_df = pd.DataFrame({
        "MJD": time,
        "North": new_north,
        "East": new_east,
        "Up": new_up
    })

    outfile = paths.ts_noise_vel_sea_dir / f"{site_name}_NEU_no_off_gap.csv"

    out_df.to_csv(
        outfile,
        index=False,
        float_format="%.6f"
    )

    print(f"Created {outfile}")