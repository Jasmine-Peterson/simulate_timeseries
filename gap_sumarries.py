##gaps

import pathlib as pl
import pandas as pd

import numpy as np
import matplotlib.pyplot as plt
import re
from datetime import datetime
from distfit import distfit
from scipy.stats import lognorm
from scipy.stats import pareto
from scipy.stats import gamma


master_dir = pl.Path.cwd()
offset_dir = master_dir/"Offsets"
all_offset_dir = offset_dir/"all_offsets"
modfit_dir = all_offset_dir/"modfit_files"
gaps_dir =master_dir/"Gaps"
output_files_dir = gaps_dir/"real_sites_tenv3"
gap_sum_dir = gaps_dir/"gap_summaries"

n_files_g = len(list(modfit_dir.glob("*.modfit")))

## Gap statistics for synthetic site generation
import pathlib as pl
import pandas as pd

master_dir = pl.Path.cwd()

gaps_dir = master_dir / "Gaps"
output_files_dir = gaps_dir / "real_sites_tenv3"
gap_sum_dir = gaps_dir / "gap_summaries"

files = list(output_files_dir.glob("*.tenv3"))
n_files = len(files)

threshold = 1  # 1 day

gap_rows = []
gap_count_rows = []
segment_rows = []

for i, file in enumerate(files, start=1):

    print(f"Processing {file} {i}/{n_files}. {n_files-i} left")

    df = pd.read_csv(
        file,
        sep=r"\s+",
        header=None
    )

    mjd = pd.to_numeric(
        df.iloc[:, 3],
        errors="coerce"
    ).dropna()

    if len(mjd) < 2:
        continue

    site = file.stem

    gaps = mjd.diff()

    big_gaps = gaps[gaps > threshold]

    # Number of gaps for this site
    gap_count_rows.append({
        "Site": site,
        "Num_gaps": len(big_gaps)
    })

    # Gap lengths
    for idx, gap in big_gaps.items():

        gap_rows.append({
            "Site": site,
            "Gap_days": gap
        })

    # Time between gaps (continuous segments)
    breakpoints = big_gaps.index

    start_idx = mjd.index[0]

    for bp in breakpoints:

        segment_days = (
            mjd.loc[bp - 1]
            - mjd.loc[start_idx]
        )

        segment_rows.append({
            "Site": site,
            "Segment_days": segment_days
        })

        start_idx = bp

    # Final segment
    segment_days = (
        mjd.iloc[-1]
        - mjd.loc[start_idx]
    )

    segment_rows.append({
        "Site": site,
        "Segment_days": segment_days
    })

# DataFrames

gap_df = pd.DataFrame(gap_rows)

gap_count_df = pd.DataFrame(gap_count_rows)

segment_df = pd.DataFrame(segment_rows)

# Save

gap_df.to_csv(
    gap_sum_dir / "gap_lengths.csv",
    index=False
)

gap_count_df.to_csv(
    gap_sum_dir / "gap_counts.csv",
    index=False
)

segment_df.to_csv(
    gap_sum_dir / "segment_lengths.csv",
    index=False
)

# Summary

print("\nGap lengths")
print(gap_df["Gap_days"].describe())

print("\nNumber of gaps per site")
print(gap_count_df["Num_gaps"].describe())

print("\nTime between gaps")
print(segment_df["Segment_days"].describe())