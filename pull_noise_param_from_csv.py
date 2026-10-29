#!/usr/bin/env python3

import sys
import pandas as pd
import ast
import sys

if len(sys.argv) != 2:
    print("Usage:")
    print("    python3 pull_noise_param_from_csv.py <csv_file>")
    sys.exit()

file = sys.argv[1]
df = pd.read_csv(file)

for _, row in df.iterrows():

    site = row["Synthetic_Site"]

    for direction in ["East", "North", "Up"]:

        noise = row[f"{direction}_Noise"]

        params = ast.literal_eval(
            row[f"{direction}_Params"]
            .replace("nan", "None")
        )

        print(
            "|".join([
                site,
                direction,
                noise,
                str(params["Sigma_1"]),
                str(params["d"]),
                str(params["AR"]),
                str(params["MA"]),
                str(params["1-phi"]),
                str(params["kappa"]),
                str(params["frac_1"]),
                str(params["Noise_2"]),
                str(params["Sigma_2"]),
                str(params["frac_2"])
            ])
        )


