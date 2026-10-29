##generate offsets and gaps, save data

import paths as paths
import pathlib as pl
import pandas as pd
import random
import os
import requests
import numpy as np
import matplotlib.pyplot as plt
import pathlib as pl
import re
from datetime import datetime
from distfit import distfit
from scipy import stats
from functions import num_offsets, offset_dist, size_of_gaps, num_of_gaps, sample_segment, gap_locations



sites = sorted({file.stem[:4] for file in paths.ts_noise_vel_sea_dir.glob("*.csv")})
#print(sites)

for site in sites:
    offset_file_name = f"{site}_offsets"
    offset_file = paths.sim_offset_dir/offset_file_name

    timeseries_file_name= f"{site}_NEU.csv"
    timeseries_file = paths.ts_noise_vel_sea_dir/timeseries_file_name

    df = offset_dist(num_offsets(), site)
    num_offsets_site = len(df)
    offset_times=[]
    #add another column with a random time for each offsets
    for n in range(num_offsets_site):
        offset_time = random.randint(51544,58118)
        offset_times.append(offset_time)
        n +=1
    df['Offset_Time'] = offset_times

    df.to_csv(offset_file,index=False)

    for j in range(num_offsets_site):
        time = df["Offset_Time"][j]
        north = df["Offset_N"][j]
        east = df["Offset_E"][j]
        up = df["Offset_U"][j]

        ts = pd.read_csv(f"{timeseries_file}")

        ts.loc[ts["MJD"] >= time, "North"] += north
        ts.loc[ts["MJD"] >= time, "East"] += east
        ts.loc[ts["MJD"] >= time, "Up"] += up
    ts.to_csv(f"{paths.ts_offsets_dir}/{timeseries_file_name}", index=False)

###gaps

gap_count_df = pd.read_csv(paths.sim_sum_dir/"gap_counts.csv")
gap_df = pd.read_csv(paths.sim_sum_dir/"gap_lengths.csv")
segment_df = pd.read_csv(paths.sim_sum_dir/"segment_lengths.csv")

for file in paths.sim_offset_dir.glob("*.csv"):
    site = file.stem[:4]
    print(f"Processing {site}")
    gap_df = gap_locations(size_of_gaps(num_of_gaps()))


    ts = pd.read_csv(file)

    mask = np.ones(len(ts), dtype=bool)

    for _, gap in gap_df.iterrows():

        mask &= ~(
            (ts["MJD"] >= gap["Gap_Start"]) &
            (ts["MJD"] <= gap["Gap_End"])
        )

    ts = ts[mask]
    outfile = paths.sim_ts_dir / file.name

    ts.to_csv(outfile, index=False)

    print(f"Wrote {outfile}")
