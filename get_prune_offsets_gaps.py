import os
import requests
import pathlib as pl
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from functions import decimal_year_to_mjd, get_steps, get_vels, clean_dist
from distfit import distfit
import json
import paths as paths

#######get data 

#import offset list file
steps_file = paths.off_gap_dir /"steps.txt"

df = pd.read_csv(
    steps_file,
    sep=r"\s+",
    header=None,
    usecols=[0, 1, 2, 3],
    engine="python"
)

n_sites = df[0].nunique()
site_list = df[0].unique()

print(n_sites)

#download tenv3 and momfit files 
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

##########prune data



#for each modfit file, get steps and output as csv
step_rows = []
vel_rows = []
for modfit_file in paths.modfit_dir.glob("*.modfit"):

    site = modfit_file.stem

    steps = get_steps(modfit_file)

    vels = get_vels(modfit_file)

    for step in steps:

        step_rows.append({
            "Site": site,
            "Date": step["Date"],
            "MJD": step["MJD"],
            "step_E": step["step_E"],
            "sigma_E": step["sigma_E"],
            "step_N": step["step_N"],
            "sigma_N": step["sigma_N"],
            "step_U": step["step_U"],
            "sigma_U": step["sigma_U"],
        })

    for vel in vels:
        vel_rows.append({
                    "Site": site,
                    "Velocity_East" : vel["Vel_E"],
                    "Velocity_North" : vel["Vel_N"],
                    "Velocity_Up" : vel["Vel_U"],
                    "Sigma_East" : vel["Sigma_E"],
                    "Sigma_North" : vel["Sigma_N"],
                    "Sigma_Up" : vel["Sigma_U"]
                })

offset_df = pd.DataFrame(step_rows)

offset_df.to_csv(paths.off_gap_dir/"global_offsets.csv", index=False)

velocity_df =pd.DataFrame(vel_rows)


###########pruning #######################

threshold_velocity = 100      # mm/yr
threshold_offset = 100        # mm
threshold_num_offsets = 20
threshold_completenes = 70        # % that must be data
threshold_num_gaps = 500
threshold_gap_size = 2737 # days this is ~7.5 years,anything longer is more than 30% of my 25year data

records = []

for modfit_file in paths.modfit_dir.glob("*.modfit"):

    site = modfit_file.stem
    tenv3_file = paths.tenv3_dir / f"{site}.tenv3"

    print(f"Processing {site}")

    # OFFSETS

    steps = get_steps(modfit_file)

    n_offsets = len(steps)

    max_offset = 0

    for step in steps:

        max_offset = max(
            max_offset,
            abs(step["step_E"]),
            abs(step["step_N"]),
            abs(step["step_U"])
        )

    # VELOCITIES

    vels = get_vels(modfit_file)

    if len(vels) > 0:

        vel = vels[0]

        vel_e = vel["Vel_E"]
        vel_n = vel["Vel_N"]
        vel_u = vel["Vel_U"]

    else:

        vel_e = float("nan")
        vel_n = float("nan")
        vel_u = float("nan")

    # GAPS

    if tenv3_file.exists():

        df = pd.read_csv(
            tenv3_file,
            sep=r"\s+",
            header=None
        )

        mjd = pd.to_numeric(
            df.iloc[:,3],
            errors="coerce"
        ).dropna()

        num_obs = len(mjd)

        expected_obs = mjd.iloc[-1] - mjd.iloc[0] + 1

        completeness = num_obs / expected_obs *100

        #threshold = 1  # days

       # gaps = mjd.diff()
       # big_gaps = gaps[gaps > threshold]

       # number_of_gaps = len(big_gaps)

        #gap_lengths = big_gaps.values.max()


    # STORE

    records.append({

        "Site": site,

        "N_Offsets": n_offsets,

        "Max_Offset": max_offset,

        "Vel_E": vel_e,
        "Vel_N": vel_n,
        "Vel_U": vel_u,

        "Completeness": completeness,
       # "Num_gaps": number_of_gaps,
        #"Max_gap_size": gap_lengths
    })

site_summary_df = pd.DataFrame(records)

site_summary_df.to_csv(
    paths.off_gap_dir / "site_summary.csv",
    index=False
)

excluded_df = site_summary_df[
    (site_summary_df["N_Offsets"] > threshold_num_offsets)
    |
    (site_summary_df["Max_Offset"] > threshold_offset)
    |
    (site_summary_df["Vel_E"].abs() > threshold_velocity)
    |
    (site_summary_df["Vel_N"].abs() < threshold_velocity)
    |
    (site_summary_df["Completeness"] > threshold_completenes)
    #|
    #(site_summary_df["Num_gaps"] > threshold_num_gaps)
    #|
    #(site_summary_df["Max_gap_size"] > threshold_gap_size)
].copy()

excluded_df.to_csv(
    paths.off_gap_dir / "excluded_sites.csv",
    index=False
)

#yeet the sbad sites
sites_to_move = excluded_df["Site"].unique()

print(f"Removing {len(sites_to_move)} sites")

for i, site in enumerate(sites_to_move, start=1):

    print(
        f"Moving {site} "
        f"({i}/{len(sites_to_move)})"
    )

    modfit_file = paths.modfit_dir / f"{site}.modfit"
    tenv3_file = paths.tenv3_dir / f"{site}.tenv3"

    if modfit_file.exists():

        modfit_file.rename(
            paths.bad_modfit_dir / modfit_file.name
        )

    if tenv3_file.exists():

        tenv3_file.rename(
            paths.bad_tenv3_dir/ tenv3_file.name
        )

print(
    f"Moved {len(sites_to_move)} sites "
    f"to bad_modfit_dir and bad_tenv3."
)

n_good = len(list(paths.modfit_dir.glob("*.modfit")))

print(f"{n_good} sites remain after pruning.")


#offset and gaps data extaction

step_rows = []
vel_rows = []
for modfit_file in paths.modfit_dir.glob("*.modfit"):

    site = modfit_file.stem

    steps = get_steps(modfit_file)

    vels = get_vels(modfit_file)

    for step in steps:

        step_rows.append({
            "Site": site,
            "Date": step["Date"],
            "MJD": step["MJD"],
            "step_E": step["step_E"],
            "sigma_E": step["sigma_E"],
            "step_N": step["step_N"],
            "sigma_N": step["sigma_N"],
            "step_U": step["step_U"],
            "sigma_U": step["sigma_U"],
        })

offset_df = pd.DataFrame(step_rows)

offset_df.to_csv(paths.off_gap_dir / "global_offsets.csv", index=False)

#number of steps per site
step_count_df = (
    offset_df
    .groupby("Site")
    .size()
    .reset_index(name="n_steps")
)

step_count_df.to_csv(
    paths.off_gap_dir / "step_counts_by_site.csv",
    index=False
)


##gaps
n_files_g = len(list(paths.modfit_dir.glob("*.modfit")))


## Gap statistics for synthetic site generation
files = list(paths.tenv3_dir.glob("*.tenv3"))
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
    paths.gap_sum_dir / "gap_lengths.csv",
    index=False
)

gap_count_df.to_csv(
    paths.gap_sum_dir / "gap_counts.csv",
    index=False
)

segment_df.to_csv(
    paths.gap_sum_dir / "segment_lengths.csv",
    index=False
)


#### summaries
print(offset_df["step_E"].abs().describe())
print(offset_df["step_N"].abs().describe())
print(offset_df["step_U"].abs().describe())
print(step_count_df["n_steps"].describe())

print("\nGap lengths")
print(gap_df["Gap_days"].describe())

print("\nNumber of gaps per site")
print(gap_count_df["Num_gaps"].describe())

print("\nTime between gaps")
print(segment_df["Segment_days"].describe())

######### histagrams


#histagram of number of offets.
plt.figure(figsize=(10,6))

plt.hist(
    step_count_df["n_steps"],
    bins=range(
        0,
        step_count_df["n_steps"].max() + 2
    )
)

plt.xlabel("Number of offsets")
plt.ylabel("Number of sites")
plt.title("Offsets per site")
plt.yscale("log")
plt.savefig(paths.dist_fig_dir/"Offsets_per_site_hist.png")
#plt.xscale("log")


#all offsets histogram (not needed, but intersting)
all_steps = pd.concat([
    offset_df["step_E"].abs(),
    offset_df["step_N"].abs(),
    offset_df["step_U"].abs()
])

print(
    all_steps.describe(
        percentiles=[0.5,0.9,0.95,0.99]
    )
)
plt.figure(figsize=(8,6))

plt.hist(
    all_steps,
    bins=100
)

plt.xlabel("Offset size (mm)")
plt.ylabel("Count")
#plt.xscale("log")
plt.yscale("log")
plt.savefig(paths.dist_fig_dir/"All_offsets_hist.png") #note, offset size capped at 100mm

fig, axes = plt.subplots(1,3, figsize=(15,5))

for ax, col in zip(
    axes,
    ["step_E","step_N","step_U"]
):
    ax.hist(offset_df[col], bins=100)
    ax.set_title(col)
    ax.set_yscale("log")
    #ax.set_xscale("log")


plt.tight_layout()
plt.savefig(paths.dist_fig_dir/"NEU_offsets_per_site_hist.png")


##histogram
fig, axes = plt.subplots(
    1, 3,
    figsize=(12, 6)
)
# Number of gaps per site
axes[0].hist(
    gap_count_df["Num_gaps"],
    bins=range(
        0,
        int(gap_count_df["Num_gaps"].max()) + 2
    )
)
axes[0].set_title("Number of Gaps per Site")
axes[0].set_xlabel("Num Gaps")
axes[0].set_ylabel("Count")

# Gap lengths
axes[1].hist(
    gap_df["Gap_days"],
    bins=100
)
axes[1].set_title("Gap Lengths")
axes[1].set_xlabel("Gap Length (days)")
axes[1].set_ylabel("Count")
axes[1].set_yscale("log")

# Segment lengths
axes[2].hist(
    segment_df["Segment_days"],
    bins=100
)
axes[2].set_title("Segment Lengths")
axes[2].set_xlabel("Segment Length (days)")
axes[2].set_ylabel("Count")
axes[2].set_yscale("log")

plt.tight_layout()

plt.savefig(
    paths.dist_fig_dir/"gap_distribution_summary.png",
    dpi=300,
    bbox_inches="tight"
)


#######dists

#offset sizes EAST
EAST_offsets = np.abs(offset_df["step_E"].dropna().values)

# fit distributions
dist_E = distfit()
results = dist_E.fit_transform(EAST_offsets)
E_dist = dist_E.model
print(E_dist)

#offset sizes NORTH
NORTH_offsets = np.abs(offset_df["step_N"].dropna().values)

# fit distributions
dist_N = distfit()
results = dist_N.fit_transform(NORTH_offsets)
N_dist = dist_N.model
print(N_dist)

#offset sizes UP
UP_offsets = np.abs(offset_df["step_U"].dropna().values)

# fit distributions
dist_U = distfit()
results = dist_U.fit_transform(UP_offsets)
U_dist = dist_U.model
print(U_dist)

#number of offsets per site
offset_num = step_count_df["n_steps"].dropna().values

# fit distributions
dist_num = distfit()
results = dist_num.fit_transform(offset_num)
num_dist = dist_num.model
print(num_dist)


num_gaps = gap_count_df["Num_gaps"].values

dist_num_gaps = distfit()
results = dist_num_gaps.fit_transform(num_gaps)
num_gaps_dist = dist_num_gaps.model
print(num_gaps_dist)

gaps_size = gap_df["Gap_days"].values

dist_gaps_size = distfit()
results = dist_gaps_size.fit_transform(gaps_size)
gaps_size_dist = dist_gaps_size.model
print(gaps_size_dist)


seg_size= segment_df["Segment_days"].values

dist_seg_size = distfit()
results = dist_seg_size.fit_transform(seg_size)
seg_size_dist = dist_seg_size.model
print(seg_size_dist)


all_offset_distributions = {
    "east": clean_dist(E_dist),
    "north": clean_dist(N_dist),
    "up": clean_dist(U_dist),
    "num_offsets": clean_dist(num_dist)
}

with open(paths.off_sum_dir/"offset_distributions.json", "w") as f:
    json.dump(all_offset_distributions, f, indent=4, default=str)


all_gap_distributions ={
    "num_gaps": clean_dist(num_gaps_dist),
    "gap_size": clean_dist(gaps_size_dist),
    "segment_size": clean_dist(seg_size_dist),
}

with open(paths.gap_sum_dir/"gaps_distributions.json", "w") as f:
    json.dump(all_gap_distributions, f, indent=4, default=str)

