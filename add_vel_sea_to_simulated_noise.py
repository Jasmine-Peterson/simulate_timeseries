import numpy as np
import pathlib as pl
import pandas as pd
import matplotlib.pyplot as plt
import paths as paths


velocity_param_file = paths.sim_param_dir/"synthetic_velocity_parameters.csv"
seasonal_param_file = paths.sim_param_dir/"synthetic_seasonals_parameters.csv"

velocity_df = pd.read_csv(velocity_param_file)
seasonals_df = pd.read_csv(seasonal_param_file)

for site_file in sorted(sites_dir.glob("*_NEU.csv")):

    site_name = site_file.stem[:4]

    df = pd.read_csv(site_file)

    time = df["MJD"]

    north_noise = df["North"].copy()
    east_noise  = df["East"].copy()
    up_noise    = df["Up"].copy()

    velocity_data = (
        velocity_df[
            velocity_df["Synthetic_Site"] == site_name
        ]
        .iloc[0]
    )

    seasonal_data = (
        seasonals_df[
            seasonals_df["Synthetic_Site"] == site_name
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

    north_seasonal = (
        seasonal_data["N_annual_sin"] * np.sin(2 * np.pi * t_ref)
        + seasonal_data["N_annual_cos"] * np.cos(2 * np.pi * t_ref)
        + seasonal_data["N_semi_sin"] * np.sin(4 * np.pi * t_ref)
        + seasonal_data["N_semi_cos"] * np.cos(4 * np.pi * t_ref)
    )

    east_seasonal = (
        seasonal_data["E_annual_sin"] * np.sin(2 * np.pi * t_ref)
        + seasonal_data["E_annual_cos"] * np.cos(2 * np.pi * t_ref)
        + seasonal_data["E_semi_sin"] * np.sin(4 * np.pi * t_ref)
        + seasonal_data["E_semi_cos"] * np.cos(4 * np.pi * t_ref)
    )

    up_seasonal = (
        seasonal_data["U_annual_sin"] * np.sin(2 * np.pi * t_ref)
        + seasonal_data["U_annual_cos"] * np.cos(2 * np.pi * t_ref)
        + seasonal_data["U_semi_sin"] * np.sin(4 * np.pi * t_ref)
        + seasonal_data["U_semi_cos"] * np.cos(4 * np.pi * t_ref)
    )

    north = north_noise + north_trend + north_seasonal
    east  = east_noise  + east_trend  + east_seasonal
    up    = up_noise    + up_trend    + up_seasonal

    out_df = pd.DataFrame({
        "MJD": time,
        "North": north,
        "East": east,
        "Up": up
    })
    outfile = output_dir / f"{site_name}_NEU.csv"

    out_df.to_csv(
        outfile,
        index=False,
        float_format="%.6f"
    )

    print(f"Created {outfile}")