import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pathlib as pl
import json

np.random.seed(42)
master_dir =pl.Path(__file__).parent
master_fig_dir =master_dir/"figures"

global_best_figs_dir = master_fig_dir / "global_best_figures"
global_best_figs_dir.mkdir(exist_ok=True)

#function for determining what direction the hector assigned number is 
def what_direction(site):
    direction_num = site[5]
    if direction_num == '0':
        direction = "East"
    elif direction_num == '1':
        direction = "North"
    elif direction_num == '2':
        direction = "Up"
    else:
        print(site)
        direction = "oopsies, the 6th character wasnt 0,1,2"
        print(direction)
    return direction

#function to create dataset for a given noise type 
def Noise_parameters_into_data(site, noisetype):
    #noises: PLWN, PL, WN, GGM, GGMWN, AR1, AR3, AR5, ARF11
    direction = what_direction(site)

    run_dir = master_dir / "hector_runs" / f"{site}_{noisetype}"
    estimatetrend_json_file = run_dir / "estimatetrend.json"

    with open(estimatetrend_json_file) as f:
        data = json.load(f)
    #print(d.keys())
    NoiseModel = data["NoiseModel"]
    driving_noise =data['driving_noise']
    noise_names = list(NoiseModel.keys())

    noise1 = noise_names[0]
    sigma1 = NoiseModel[noise1]['sigma']
    d_param = NoiseModel[noise1]['d']
    frac1 = NoiseModel[noise1]['fraction']
    ar = ma = one_less_phi = kappa =noise2 = sigma2 =frac2 =np.nan

    if noisetype == 'PLWN':
        
        kappa = NoiseModel[noise1]['kappa']
        ar = ma = one_less_phi = np.nan
        
        noise2 = noise_names[1]
        sigma2 =NoiseModel[noise2]['sigma']
        frac2 = NoiseModel[noise2]['fraction']

    elif noisetype == 'PL':
        kappa = NoiseModel[noise1]['kappa']
    elif noisetype == 'WN':
        d_param = np.nan
    elif noisetype == "GGM":
        kappa = NoiseModel[noise1]['kappa']
        one_less_phi =NoiseModel[noise1]['1-phi']
    elif noisetype == "GGMWN":
        kappa = NoiseModel[noise1]['kappa']
        one_less_phi =NoiseModel[noise1]['1-phi']

        noise2 = noise_names[1]
        sigma2 =NoiseModel[noise2]['sigma']
        frac2 = NoiseModel[noise2]['fraction']
    elif noisetype in ["AR1" ,"AR3" ,"AR5", "ARFI11"]:
        ar = "[" + " ".join(map(str, NoiseModel[noise1]["AR"])) + "]"
        ma = "[" + " ".join(map(str, NoiseModel[noise1]["MA"])) + "]"
    else:
        print("oopsies no noise?")

    output = [
        site, 
        direction,
        noisetype,
        driving_noise,
        noise1,
        sigma1,
        d_param,
        ar,
        ma,
        one_less_phi,
        kappa,
        frac1,
        noise2,
        sigma2,
        frac2
        ]
    return output

summary_dir = master_dir / "master_summaries"
output_dir = master_dir / "noise_parameters"

noise_parameters_headers = ['Site', 'Direction', 'Noise_Type', 'SD_of_driving_noise', 'Noise_1', 'Sigma_1', 'd', 'AR', 'MA', '1-phi', 'kappa', 'frac_1', 'Noise_2', 'Sigma_2', 'frac_2']
noise_parameters_database = []
noise_param_east =[]
noise_param_north =[]
noise_param_up=[]


#for each summary file, find the best noise and make a file with all parameters for that best noise
for summary_file in summary_dir.glob("*.csv"):

    basename = summary_file.stem[:6]

    df = pd.read_csv(summary_file)

    min_BIC = df.iloc[0:,2].min()
    best_row= df.iloc[:,2].idxmin()
    best_noise = df.iloc[best_row,0]
    print("For station", basename, "Best noise model:", best_noise)

    run_dir = master_dir / "hector_runs" / f"{basename}_{best_noise}"
    fig_dir = run_dir / "figures"

    

    #copy the figures to the global_best_figures directory
    for fig_file in fig_dir.glob("*.png"):
        new_fig_file = global_best_figs_dir / f"{basename}_{best_noise}_{fig_file.name}"
        fig_file.rename(new_fig_file)

    estimatetrend_json_file = run_dir / "estimatetrend.json"
    with open(estimatetrend_json_file) as f:
        data = json.load(f)
    #print(d.keys())
    NoiseModel = data["NoiseModel"]
    print(basename, NoiseModel)
    data_row  = Noise_parameters_into_data(basename, best_noise)
    noise_parameters_database.append(data_row)
    
    direction = what_direction(basename)
    if direction == "East":
        noise_param_east.append(data_row)
    elif direction =="North":
        noise_param_north.append(data_row)
    elif direction == "Up":
        noise_param_up.append(data_row)

noise_parameters_df = pd.DataFrame( noise_parameters_database, columns = noise_parameters_headers)
noise_parameters_df = noise_parameters_df.sort_values("Site")

noise_param_east_df = pd.DataFrame( noise_param_east, columns = noise_parameters_headers)
noise_param_north_df =pd.DataFrame( noise_param_north, columns = noise_parameters_headers)
noise_param_up_df =pd.DataFrame( noise_param_up, columns = noise_parameters_headers)

##save a copy
noise_parameters_df.to_csv(output_dir /"noise_parameters_all.csv", index=False)
noise_param_east_df.to_csv(output_dir /"noise_parameters_east.csv", index=False)
noise_param_north_df.to_csv(output_dir /"noise_parameters_north.csv", index=False)
noise_param_up_df.to_csv(output_dir /"noise_parameters_up.csv", index=False)
    

##pick noise type for sythetic sites

# Build observed station noise-pattern table

noise_parameters_df["Station"] = (
    noise_parameters_df["Site"]
    .str[:-2]
)

station_patterns = (
    noise_parameters_df
    .pivot(
        index="Station",
        columns="Direction",
        values="Noise_Type"
    )
)

# Build lookup dictionaries by direction and noise type


east_noise_dfs = {
    noise: noise_param_east_df[
        noise_param_east_df["Noise_Type"] == noise
    ]
    for noise in noise_param_east_df["Noise_Type"].unique()
}

north_noise_dfs = {
    noise: noise_param_north_df[
        noise_param_north_df["Noise_Type"] == noise
    ]
    for noise in noise_param_north_df["Noise_Type"].unique()
}

up_noise_dfs = {
    noise: noise_param_up_df[
        noise_param_up_df["Noise_Type"] == noise
    ]
    for noise in noise_param_up_df["Noise_Type"].unique()
}


# Generate 50 synthetic stations


synthetic_stations = []
synthetic_stations_anon = []

for i in range(50):

    # Bootstrap a real station pattern
    pattern = (
        station_patterns
        .sample(n=1, replace=True)
        .iloc[0]
    )

    east_noise = pattern["East"]
    north_noise = pattern["North"]
    up_noise = pattern["Up"]

    # Bootstrap complete parameter rows
    east_params = (
        east_noise_dfs[east_noise]
        .sample(n=1, replace=True)
        .iloc[0]
    )

    north_params = (
        north_noise_dfs[north_noise]
        .sample(n=1, replace=True)
        .iloc[0]
    )

    up_params = (
        up_noise_dfs[up_noise]
        .sample(n=1, replace=True)
        .iloc[0]
    )
    east_params_anon = east_params.to_dict()
    east_params_anon["Site"] = f"FS{i+1:02d}_0"

    north_params_anon = north_params.to_dict()
    north_params_anon["Site"] = f"FS{i+1:02d}_1"

    up_params_anon = up_params.to_dict()
    up_params_anon["Site"] = f"FS{i+1:02d}_2"

    synthetic_stations.append({
        "Synthetic_Site": f"FS{i+1:02d}",

        "East_Noise": east_noise,
        "East_Params": east_params.to_dict(),

        "North_Noise": north_noise,
        "North_Params": north_params.to_dict(),

        "Up_Noise": up_noise,
        "Up_Params": up_params.to_dict()
    })

    synthetic_stations_anon.append({
        "Synthetic_Site": f"FS{i+1:02d}",

        "East_Noise": east_noise,
        "East_Params": east_params_anon,

        "North_Noise": north_noise,
        "North_Params": north_params_anon,

        "Up_Noise": up_noise,
        "Up_Params": up_params_anon
    })
   
synthetic_stations_df = pd.DataFrame(synthetic_stations)
synthetic_stations_anon_df = pd.DataFrame(synthetic_stations_anon)

print(synthetic_stations_df.head())

# Save
synthetic_stations_df.to_csv(
    f"{output_dir}/synthetic_station_noise_parameters.csv",
    index=False
)
synthetic_stations_anon_df.to_csv(
    f"{output_dir}/synthetic_station_noise_anon_parameters.csv",
    index=False
)

##now use params to build noise in hector