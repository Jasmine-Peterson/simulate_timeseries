import os
import requests
import pathlib as pl
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from functions import decimal_year_to_mjd, get_steps, get_vels, clean_dist
from distfit import distfit
from scipy.stats import lognorm, genextreme, binom
import json
import paths as paths


#read files
offset_df = pd.read_csv(paths.off_gap_dir/"global_significant_offsets.csv")
step_count_df = pd.read_csv(paths.off_gap_dir/"sig_offset_counts_by_site.csv")
gap_df = pd.read_csv(paths.gap_sum_dir/"gap_lengths.csv")
gap_count_df = pd.read_csv(paths.gap_sum_dir/"gap_counts.csv")
segment_df =pd.read_csv(paths.gap_sum_dir/"segment_lengths.csv")


def what_direction(offset_name):
    if offset_name == "offset_E":
        return "east"
    elif offset_name == "offset_N":
        return "north"
    elif offset_name == "offset_U":
        return "up"
    else:
        raise ValueError(f"Invalid step name: {offset_name}")



#### summaries
print(offset_df["offset_E"].abs().describe())
print(offset_df["offset_N"].abs().describe())
print(offset_df["offset_U"].abs().describe())
print(step_count_df["n_offsets"].describe())

print("\nGap lengths")
print(gap_df["Gap_days"].describe())

print("\nNumber of gaps per site")
print(gap_count_df["Num_gaps"].describe())

print("\nTime between gaps")
print(segment_df["Segment_days"].describe())


#######dists########################################################################################
#offset sizes EAST
EAST_offsets = np.abs(offset_df["offset_E"].dropna().values)

# fit distributions
dist_E = distfit()
results = dist_E.fit_transform(EAST_offsets)
E_dist = dist_E.model
print(f'East distribution {E_dist}')

#offset sizes NORTH
NORTH_offsets = np.abs(offset_df["offset_N"].dropna().values)

# fit distributions
dist_N = distfit()
results = dist_N.fit_transform(NORTH_offsets)
N_dist = dist_N.model
print(f'North distribution {N_dist}')

#offset sizes UP
UP_offsets = np.abs(offset_df["offset_U"].dropna().values)

# fit distributions
dist_U = distfit()
results = dist_U.fit_transform(UP_offsets)
U_dist = dist_U.model
print(f'Up distribution {U_dist}')

#number of offsets per site
offset_num = step_count_df["n_offsets"].dropna().values

# fit distributions
dist_num = distfit()
results = dist_num.fit_transform(offset_num)
num_dist = dist_num.model
print(f'Number of offsets distribution {num_dist}')

print(dist_num.summary)


all_offset_distributions = {
    "east": clean_dist(E_dist),
    "north": clean_dist(N_dist),
    "up": clean_dist(U_dist),
    "num_offsets": clean_dist(num_dist)
}

with open(paths.off_sum_dir/"new_offset_distributions.json", "w") as f:
    json.dump(all_offset_distributions, f, indent=4, default=str)



num_gaps = gap_count_df["Num_gaps"].values

dist_num_gaps = distfit(method = 'discrete')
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




all_gap_distributions ={
    "num_gaps": clean_dist(num_gaps_dist),
    "gap_size": clean_dist(gaps_size_dist),
    "segment_size": clean_dist(seg_size_dist),
}

with open(paths.gap_sum_dir/"new_gaps_distributions.json", "w") as f:
    json.dump(all_gap_distributions, f, indent=4, default=str)





######### histagrams


#histagram of number of offets.
plt.figure(figsize=(10,6))

plt.hist(
    step_count_df["n_offsets"],
    bins=range(
        0,
        step_count_df["n_offsets"].max() + 2
    )
)

plt.xlabel("Number of offsets")
plt.ylabel("Number of sites")
plt.title("Offsets per site")
plt.yscale("log")
plt.savefig(paths.dist_fig_dir/"num_Offsets_per_site_hist.png")
#plt.xscale("log")


#num offsets density
dist = all_offset_distributions["num_offsets"]

plt.figure(figsize=(10,6))

print(dist)
k = 1 
n= dist['n']
p= dist['p']
loc = dist['loc']

data = np.abs(step_count_df["n_offsets"].dropna().values)

x_vals = np.linspace(data.min(), data.max(), 500)

dist_data = binom.pmf(k,n,p, loc)
#k-loc, n, p

print(data.min(), data.max())


#plt.hist(step_count_df["n_offsets"],bins=17,density=True, alpha=0.6)
plt.plot(x_vals, dist_data,  'r-', lw=2, label=f"{dist['name']} fit")


plt.xlabel("Number of offsets")
plt.ylabel("Frequency")
plt.title("Offsets per site")
#plt.yscale("log")
plt.savefig(paths.dist_fig_dir/"Offsets_per_site_hist.png")
#plt.xscale("log")



#all offsets histogram (not needed, but intersting)
all_steps = pd.concat([
    offset_df["offset_E"].abs(),
    offset_df["offset_N"].abs(),
    offset_df["offset_U"].abs()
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
plt.savefig(paths.dist_fig_dir/"new_All_offsets_hist.png") #note, offset size capped at 100mm


#size offets each direction

f = open(paths.off_sum_dir/"sig_offset_distributions.json", "r") 
dists = json.load(f)

fig, axes = plt.subplots(1,3, figsize=(15,5))

for ax, col in zip(
    axes,
    ["offset_E","offset_N","offset_U"]
):
    direction = what_direction(col)
    dist = dists[direction]

    print(dist)
    s = dist['arg']
    loc = dist['loc']
    scale = dist['scale']

    data = np.abs(offset_df[col].dropna().values)
    x_vals = np.linspace(data.min(), data.max(), 500)
    ax.hist(data, bins=100, density=True, alpha=0.6)

    if direction in ("east", "north"):
        dist_data  = lognorm.pdf(x_vals, s, loc=loc, scale=scale)
    if direction == "up":
        dist_data = genextreme.pdf(x_vals, s, loc=loc, scale = scale)

    ax.plot(x_vals, dist_data,  'r-', lw=2, label=f'{dist['name']} fit')
    ax.set_xlabel("Size of Offset")
    ax.set_ylabel("Frequency of Offsets")

    ax.set_title(col)
    #ax.set_yscale("log")

    print(data.min(), data.max())

    
plt.title("test")
plt.tight_layout()
plt.savefig(paths.dist_fig_dir/"NEU_sig_offsets_per_site_abs_denisty_hist_with_dist.png")

##as count
fig, axes = plt.subplots(1,3, figsize=(15,5))

for ax, col in zip(
    axes,
    ["offset_E","offset_N","offset_U"]
):
    direction = what_direction(col)
    dist = dists[direction]


    print(dist)
    s = dist['arg']
    loc = dist['loc']
    scale = dist['scale']

    data = np.abs(offset_df[col].dropna().values)
    x_vals = np.linspace(data.min(), data.max(), 500)
    ax.hist(data, bins=100, alpha=0.6)

    if direction in ("east", "north"):
        dist_data  = lognorm.pdf(x_vals, s=s, loc=loc, scale=scale)*len(data)*1
    if direction == "up":
        dist_data = genextreme.pdf(x_vals, c=s, loc=loc, scale = scale)*len(data)*1

    ax.plot(x_vals, dist_data,  'r-', lw=2, label=f'{dist['name']} fit')
    ax.set_xlabel("Size of Offset")
    ax.set_ylabel("Frequency of Offsets")

    ax.set_title(col)
    ax.set_yscale("log")

    print(data.min(), data.max())

    

plt.tight_layout()
plt.savefig(paths.dist_fig_dir/"NEU_sig_offsets_per_site_abs_count_hist_with_dist.png")




##histograms for gaps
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

