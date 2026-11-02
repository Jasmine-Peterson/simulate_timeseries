##generate offsets and gaps, save data

import paths as paths
import pathlib as pl
import pandas as pd
import random
import numpy as np
import matplotlib.pyplot as plt
import pathlib as pl
from distfit import distfit
from scipy import stats
from functions import num_offsets, offset_dist, size_of_gaps, num_of_gaps, sample_segment, gap_locations


sites = sorted({file.stem[:4] for file in paths.ts_noise_vel_sea_dir.glob("*.csv")})
#print(sites)

all_offsets = []
all_gaps = []

offset_dist_file = paths.off_sum_dir/"offset_distributions.json"

for site in sites:

    ts_file = paths.ts_noise_vel_sea_dir / f"{site}_NEU_no_off_gap.csv"
    ts = pd.read_csv(ts_file)

    offsets = offset_dist(
        num_offsets(offset_dist_file),
        site,
        offset_dist_file
    )

    total_offsets = len(offsets)

    offset_times = [
        random.randint(51544, 58118)
        for _ in range(total_offsets)
    ]

    offsets["Offset_Time"] = offset_times

    for j, row in offsets.iterrows():

        all_offsets.append({
            "Site": site,
            "Offset_Count": j + 1,
            "Total_Offsets": total_offsets,
            "Offset_Time": row["Offset_Time"],
            "Offset_E": row["Offset_E"],
            "Offset_N": row["Offset_N"],
            "Offset_U": row["Offset_U"]
        })

        ts.loc[ts["MJD"] >= row["Offset_Time"],"East"] += row["Offset_E"]
        ts.loc[ts["MJD"] >= row["Offset_Time"],"North"] += row["Offset_N"]
        ts.loc[ts["MJD"] >= row["Offset_Time"],"Up"] += row["Offset_U"]

    ts.to_csv(
        paths.ts_offsets_dir / f"{site}_NEU_offsets.csv",
        index=False
    )

pd.DataFrame(all_offsets).to_csv(
    paths.sim_sum_dir / "all_offsets.csv",
    index=False
)

###gaps


gaps_dist_file = paths.gap_sum_dir/"gaps_distributions.json"


for file in paths.ts_offsets_dir.glob("*_NEU_offsets.csv"):

    site = file.stem[:4]
    print(f"Processing {site}")

    ts = pd.read_csv(file)

    gaps = gap_locations(size_of_gaps(num_of_gaps(gaps_dist_file), gaps_dist_file), gaps_dist_file)

    START_MJD = 51544
    END_MJD = 60675

    total_days = END_MJD - START_MJD + 1
    max_allowed_missing_days = 0.3 * total_days
    total_gaps = []

    for j, gap in gaps.iterrows():
        gap_length = (gap["Gap_End"]- gap["Gap_Start"]+ 1)
        total_gaps.append(gap_length)
    total_missing_days = sum(total_gaps)

    while total_missing_days > max_allowed_missing_days:
        gaps = gap_locations(size_of_gaps(num_of_gaps(gaps_dist_file), gaps_dist_file), gaps_dist_file)
        total_gaps = []
        for j, gap in gaps.iterrows():
            gap_length = (gap["Gap_End"]- gap["Gap_Start"]+ 1)
            total_gaps.append(gap_length)
        total_missing_days = sum(total_gaps)

    total_gaps = len(gaps)

    mask = np.ones(len(ts), dtype=bool)

    for j, gap in gaps.iterrows():

        gap_length = (gap["Gap_End"]- gap["Gap_Start"]+ 1)

        all_gaps.append({
            "Site": site,
            "Gap_Count": j + 1,
            "Total_Gaps": total_gaps,
            "Gap_Start": gap["Gap_Start"],
            "Gap_End": gap["Gap_End"],
            "Gap_Length": gap_length
        })

        mask &= ~(
            (ts["MJD"] >= gap["Gap_Start"])
            &
            (ts["MJD"] <= gap["Gap_End"])
        )

    ts = ts[mask]

    ts.to_csv(
        paths.final_ts_dir / f"{site}_NEU.csv",
        index=False
    )

pd.DataFrame(all_gaps).to_csv(
    paths.sim_sum_dir / "all_gaps.csv",
    index=False
)

#all offsets all_gaps
offsets_df = pd.DataFrame(all_offsets)

gaps_df = pd.DataFrame(all_gaps)

offsets_df["Gap_Start"] = np.nan
offsets_df["Gap_End"] = np.nan

for i, offset in offsets_df.iterrows():

    site = offset["Site"]
    offset_time = offset["Offset_Time"]

    site_gaps = gaps_df[
        gaps_df["Site"] == site
    ]

    match = site_gaps[
        (site_gaps["Gap_Start"] <= offset_time)
        &
        (offset_time <= site_gaps["Gap_End"])
    ]

    if len(match) > 0:

        offsets_df.loc[i, "Gap_Start"] = (
            match.iloc[0]["Gap_Start"]
        )

        offsets_df.loc[i, "Gap_End"] = (
            match.iloc[0]["Gap_End"]
        )


offsets_df.to_csv(
    paths.answ_dir / "answer_key.csv",
    index=False
)