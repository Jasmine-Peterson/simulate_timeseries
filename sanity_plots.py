##sanityb check figures

import pandas as pd
import numpy as np
import paths as paths
import matplotlib.pyplot as plt


plot_dir = paths.ts_fig_dir


fig, (ax_e, ax_n, ax_u) = plt.subplots(
        3, 1,
        figsize=(10, 12),
        sharex=True
    )
for ts_file in sorted(paths.final_ts_dir.glob("*.csv")):

    df = pd.read_csv(ts_file)

    ax_e.plot(df.iloc[:, 0], df.iloc[:, 2], alpha=0.5)

    ax_n.plot(df.iloc[:, 0], df.iloc[:, 1], alpha=0.5)

    ax_u.plot(df.iloc[:, 0], df.iloc[:, 3], alpha=0.5)

    ax_e.set_title("East")
    ax_n.set_title("North")
    ax_u.set_title("Up")

    ax_u.set_xlabel("MJD")
    ax_e.set_ylabel("mm")
    ax_n.set_ylabel("mm")
    ax_u.set_ylabel("mm")

    fig.tight_layout()

plt.savefig(plot_dir/"all_final_offsets.png", dpi=300, bbox_inches="tight")
plt.close(fig) 



fig, (ax_e, ax_n, ax_u) = plt.subplots(
        3, 1,
        figsize=(10, 12),
        sharex=True
    )
for ts_file in sorted(paths.sim_noise_csv.glob("*.csv")):

    df = pd.read_csv(ts_file)

    ax_e.plot(df.iloc[:, 0], df.iloc[:, 2], alpha=0.5)

    ax_n.plot(df.iloc[:, 0], df.iloc[:, 1], alpha=0.5)

    ax_u.plot(df.iloc[:, 0], df.iloc[:, 3], alpha=0.5)

    ax_e.set_title("East")
    ax_n.set_title("North")
    ax_u.set_title("Up")

    ax_u.set_xlabel("MJD")
    ax_e.set_ylabel("mm")
    ax_n.set_ylabel("mm")
    ax_u.set_ylabel("mm")

    fig.tight_layout()

plt.savefig(plot_dir/"all_simulated_noise.png", dpi=300, bbox_inches="tight")
plt.close(fig) 



fig, (ax_e, ax_n, ax_u) = plt.subplots(
        3, 1,
        figsize=(10, 12),
        sharex=True
    )
for ts_file in sorted(paths.ts_noise_vel_sea_dir.glob("*.csv")):

    df = pd.read_csv(ts_file)

    ax_e.plot(df.iloc[:, 0], df.iloc[:, 2], alpha=0.5)

    ax_n.plot(df.iloc[:, 0], df.iloc[:, 1], alpha=0.5)

    ax_u.plot(df.iloc[:, 0], df.iloc[:, 3], alpha=0.5)

    ax_e.set_title("East")
    ax_n.set_title("North")
    ax_u.set_title("Up")

    ax_u.set_xlabel("MJD")
    ax_e.set_ylabel("mm")
    ax_n.set_ylabel("mm")
    ax_u.set_ylabel("mm")

    fig.tight_layout()

plt.savefig(plot_dir/"all_timeseries_before_offsets.png", dpi=300, bbox_inches="tight")
plt.close(fig) 


##real sites noise plot

fig, (ax_e, ax_n, ax_u) = plt.subplots(
        3, 1,
        figsize=(10, 12),
        sharex=True
    )
for ts_file in sorted(paths.best_noise_dir.glob("*.mom")):

    ts_file_name = ts_file.name
    site, direction, noise = ts_file_name.split("_")


    df = pd.read_csv(
        ts_file,
        sep=r"\s+",
        comment="#",
        header=None
    )


    if direction == "0":
        ax_e.plot(df.iloc[:, 0], df.iloc[:, 1], alpha=0.5)

    elif direction == "1":
        ax_n.plot(df.iloc[:, 0], df.iloc[:, 1], alpha=0.5)

    elif direction == "2":
        ax_u.plot(df.iloc[:, 0], df.iloc[:, 1], alpha=0.5)


    ax_e.set_title("East")
    ax_n.set_title("North")
    ax_u.set_title("Up")

    ax_u.set_xlabel("MJD")
    ax_e.set_ylabel("mm")
    ax_n.set_ylabel("mm")
    ax_u.set_ylabel("mm")

    fig.tight_layout()

plt.savefig(plot_dir/"all_real_best_noise.png", dpi=300, bbox_inches="tight")
plt.close(fig) 

##ALL TIMESERIES, by site


for ts_file in sorted(paths.final_ts_dir.glob("*.csv")):
    fig, (ax_e, ax_n, ax_u) = plt.subplots(
        3, 1,
        figsize=(10, 12),
        sharex=True
    )
    site = ts_file.stem[:4]

    df = pd.read_csv(ts_file)

    ax_e.plot(df.iloc[:, 0], df.iloc[:, 2], 'b', alpha=0.5)

    ax_n.plot(df.iloc[:, 0], df.iloc[:, 1], 'b', alpha=0.5)

    ax_u.plot(df.iloc[:, 0], df.iloc[:, 3], 'b', alpha=0.5)

    ax_e.set_title("East")
    ax_n.set_title("North")
    ax_u.set_title("Up")

    ax_u.set_xlabel("MJD")
    ax_e.set_ylabel("mm")
    ax_n.set_ylabel("mm")
    ax_u.set_ylabel("mm")

    fig.tight_layout()

    plt.savefig(f"{plot_dir}/All_timeseries_plots/{site}_final_timeseries.png", dpi=300, bbox_inches="tight")
    plt.close(fig) 
