##modidy the simulated tvs "noise"

import paths as paths
import numpy as np
import pandas as pd

params_df = pd.read_csv(paths.sim_param_dir/"tvs_params.csv")

sites = params_df["Site"]

for site in sites:

    annual_file_dir = paths.tvs_a_dir/site
    for file in annual_file_dir.glob("*.mom"):
        file_name = file.stem[:6]
        print(file_name)
