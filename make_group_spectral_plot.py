from pathlib import Path
from collections import defaultdict
import pandas as pd
import matplotlib.pyplot as plt
import paths as paths

s = 31557600.0

expected_noises = ["WN", "PL", "PLWN", "GGM", "GGMWN"]

# ==========================================================
# Get direction from number
# ==========================================================

def what_direction(direction_number):
    if direction_number == "0":
        return "East"
    elif direction_number == "1":
        return "North"
    elif direction_number == "2":
        return "Up"
    else:
        return f"Unknown ({direction_number})"

# ==========================================================
# Group directories by site and direction
# ==========================================================

groups = defaultdict(lambda: defaultdict(list))

for run_dir in paths.hector_run_dir.iterdir():

    if not run_dir.is_dir():
        continue

    site, direction, noise = run_dir.name.split("_")

    groups[site][direction].append(run_dir)

# ==========================================================
# Colours
# ==========================================================

noise_colours = {
    "WN": "#00bcd4",
    "PL": "#e31a1c",
    "PLWN": "#e660b9",
    "GGM": "#206E0C",
    "GGMWN": "#78E45D"
}
noise_line = {
    "WN": "-",
    "PL": "--",
    "PLWN": "--",
    "GGM": "-.",
    "GGMWN": (0, (3, 1, 1, 1)),  # custom
}

# ==========================================================
# One figure per site
# ==========================================================

for site in sorted(groups):

    fig, axes = plt.subplots(
        3,
        1,
        figsize=(8, 12),
        sharex=True,
        sharey=True
    )

    # Show x-axis tick labels on all panels
    for tick_ax in axes[:-1]:
        tick_ax.tick_params(
            axis="x",
            which="both",
            labelbottom=True
        )

    for direction in ["0", "1", "2"]:

        #find best noise
        summary_file = paths.noise_sum_dir / f"{site}_{direction}_summary.csv"

        df = pd.read_csv(summary_file)

        best_row = df.iloc[:, 2].idxmin()
        best_noise = df.iloc[best_row, 0]
        

        ax = axes[int(direction)]
        direction_name = what_direction(direction)

        plotted_noise = set()

        for run_dir in sorted(groups[site][direction]):

            noise = run_dir.name.split("_")[2]

            colour = noise_colours.get(noise, "black")

            estimate_file = run_dir / "estimatespectrum.out"
            model_file = run_dir / "modelspectrum.out"

            if not estimate_file.exists() or not model_file.exists():
                continue

            plotted_noise.add(noise)

            estimate_df = pd.read_csv(
                estimate_file,
                sep=r"\s+",
                header=None
            )

            model_df = pd.read_csv(
                model_file,
                sep=r"\s+",
                header=None
            )

            # Estimated spectrum
            ax.loglog(
                estimate_df[0] * s,
                estimate_df[1] / s,
                ".",
                color="blue",
                markersize=2,
                alpha=0.5
            )

            # Model spectrum
            ax.loglog(
                model_df[0] * s,
                model_df[1] / s,
                linestyle = noise_line[noise],
                color=colour,
                linewidth=2
            )
            if noise == best_noise:
                best_model_df = model_df.copy()
                best_colour = colour
                best_linestyle = noise_line[noise]

        if best_noise is not None:
            ax.loglog(
                best_model_df[0] * s,
                best_model_df[1] / s,
                linestyle=best_linestyle,
                color=best_colour,
                linewidth=2,
                zorder=100
            )

        handles = []
        labels = []

        for noise in expected_noises:

            handle = plt.Line2D(
                [0],
                [0],
                color=noise_colours[noise],
                linestyle=noise_line[noise],
                linewidth=2
            )
            if noise == best_noise:
                label = f"{noise} *"

            elif noise in plotted_noise:
                label = noise

            handles.append(handle)
            labels.append(label)

        ax.legend(
            handles,
            labels,
            fontsize=8,
            loc="best"
        )

        ax.set_aspect('equal', adjustable='box')
        ax.set_title(f"Direction {direction_name}")
        ax.set_ylabel(r"Power (mm$^2$/cpy)")
        ax.set_xlabel("Frequency (cpy)")

    fig.suptitle(site)
    for ax in axes:
        ax.set_aspect('equal', adjustable='box')

    fig.tight_layout(rect=[0, 0, 1, 0.98])

    plt.savefig(
        paths.PSD_real_dir/ f"{site}_psd.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(f"Saved {site}_psd.png")