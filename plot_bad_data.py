from pathlib import Path
from collections import defaultdict
import pandas as pd
import matplotlib.pyplot as plt

master_dir = Path(__file__).resolve().parent

gaps_dir =master_dir/"Gaps"
offset_dir = master_dir/"Offsets"
all_offset_dir = offset_dir/"all_offsets"
master_fig_dir = master_dir/"figures"

bad_fig_dir = master_fig_dir/"bad_sites_plots"
bad_dir = all_offset_dir/"bad_data"
bad_tenv3_dir = gaps_dir/"bad_data"

offset_threshold = 20 #number of offsets
size_threshold = 100 #100 mm size of offsets

for file in bad_tenv3_dir.glob("*.tenv3"):
    site = file.stem[:4]

    df = pd.read_csv(file, skiprows=1, sep=r"\s+")

    mjd = df.iloc[:,3]
    east = df.iloc[:,8] *1000
    north = df.iloc[:,10]*1000
    up = df.iloc[:,12] *1000

    years = (mjd - 51544.0) / 365.25 +2000

    reason_lines = []

    modfit_file = bad_dir / f"{site}.modfit"

    if modfit_file.exists():

        offsets = []

        with open(modfit_file) as f:
            lines = f.readlines()

        for i, line in enumerate(lines):

            if line.startswith("Step:"):

                epoch = float(line.split()[-1])

                step_e = float(
                    lines[i + 1].split(":")[1].split("+/-")[0]
                )

                step_n = float(
                    lines[i + 2].split(":")[1].split("+/-")[0]
                )

                step_u = float(
                    lines[i + 3].split(":")[1].split("+/-")[0]
                )

                offsets.append(
                    {
                        "epoch": epoch,
                        "east": step_e,
                        "north": step_n,
                        "up": step_u,
                    }
                )

        offset_epochs = [off["epoch"] for off in offsets]

        num_offsets = len(offsets)

        if num_offsets > offset_threshold:

            reason_lines.append(
                f"Excluded: {num_offsets} offsets "
                f"(threshold = {offset_threshold})"
            )

        large_offsets = []

        for off in offsets:

            largest_component = max(
                abs(off["east"]),
                abs(off["north"]),
                abs(off["up"])
            )

            if largest_component > size_threshold:

                large_offsets.append(
                    (
                        off["epoch"],
                        off["east"],
                        off["north"],
                        off["up"],
                        largest_component,
                    )
                )

        if large_offsets:

            reason_lines.append(
                f"Offsets > {size_threshold} mm: "
                f"{len(large_offsets)}"
            )

            for epoch, e, n, u, _ in sorted(
                large_offsets,
                key=lambda x: x[4],
                reverse=True
            ):

                reason_lines.append(
                    f"{epoch:.3f}: "
                    f"E={e:.1f}, "
                    f"N={n:.1f}, "
                    f"U={u:.1f}"
                )

    else:

        reason_lines.append("No modfit file found")

    reason_text = "\n".join(reason_lines)

    fig, axes = plt.subplots(
        3,
        1,
        figsize=(12, 8),
        sharex=True
    )

    axes[0].plot(years, north, "b.")
    axes[0].set_ylabel("North (mm)")
    axes[2].set_xlabel("Year")
    axes[0].set_title("North")
    
    axes[1].plot(years, east, "g.")
    axes[1].set_ylabel("East (mm)")
    axes[2].set_xlabel("Year")
    axes[1].set_title("East")

    axes[2].plot(years, up, "r.")
    axes[2].set_ylabel("Up (mm)")
    axes[2].set_xlabel("Year")
    axes[2].set_title("Up")
    
    for ax in axes:
        for epoch in offset_epochs:
            ax.axvline(
                epoch,
                linestyle="--",
                color="cyan",
                linewidth=1,
                alpha=0.7
            )

    fig.suptitle(site)

    fig.text(
        0.01,
        0.01,
        reason_text,
        fontsize=12,
        family="monospace",
        ha="left",
        va="bottom"
    )

    plt.tight_layout(rect=[0, 0.15, 1, 0.97])

    plt.savefig(
        bad_fig_dir / f"bad_{site}.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(f"Saved bad_{site}.png")
