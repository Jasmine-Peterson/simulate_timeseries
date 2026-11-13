import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pathlib as pl
import json
import paths as paths
import shutil

np.random.seed(42)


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

    run_dir = paths.hector_run_dir / f"{site}_{noisetype}"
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

noise_parameters_headers = ['Site', 'Direction', 'Noise_Type', 'SD_of_driving_noise', 'Noise_1', 'Sigma_1', 'd', 'AR', 'MA', '1-phi', 'kappa', 'frac_1', 'Noise_2', 'Sigma_2', 'frac_2']
noise_parameters_database = []
noise_param_east =[]
noise_param_north =[]
noise_param_up=[]


#for each summary file, find the best noise and make a file with all parameters for that best noise
for summary_file in paths.param_sum_dir.glob("*.csv"):

    basename = summary_file.stem[:6]

    df = pd.read_csv(summary_file)

    # sort by BIC column (column 2)
    sorted_df = df.sort_values(df.columns[2])

    best_noise = sorted_df.iloc[0, 0]
    best_bic = sorted_df.iloc[0, 2]

    second_noise = sorted_df.iloc[1, 0]
    second_bic = sorted_df.iloc[1, 2]

    delta_bic = second_bic - best_bic

    chosen_noise = best_noise

    # if models are effectively tied, prefer a PL model
    if delta_bic < 2:

        top_models = sorted_df.iloc[:2, 0].tolist()

        pl_models = [m for m in top_models if "PL" in str(m)]

        if pl_models:
            chosen_noise = pl_models[0]

    print(
        f"For site {basename}: "
        f"best={best_noise} ({best_bic:.2f}), "
        f"second={second_noise} ({second_bic:.2f}), "
        rf"$\delta BIC={delta_bic:.2f}, "
        f"chosen={chosen_noise}"
    )

    run_dir = paths.hector_run_dir / f"{basename}_{chosen_noise}"

    mom_dir = run_dir/"mom_files"
    fig_dir = run_dir / "figures"
    print(run_dir)
    print(fig_dir)
    print(fig_dir.exists())
    #copy mom file for chosen noise to best_noise_dir
    good_file = mom_dir/f"{basename}_{chosen_noise}.mom"

    new_good_file = paths.best_noise_dir/good_file.name
    shutil.copy(good_file, new_good_file)
    

    #copy the figures to the global_best_figures directory
    fig_file = f"{fig_dir / basename}_{chosen_noise}_triple_plot.png"
    new_fig_file = paths.best_noise_fig_dir / f"{basename}_{chosen_noise}_triple_plot.png"
    shutil.copy(fig_file, new_fig_file)


    estimatetrend_json_file = run_dir / "estimatetrend.json"
    with open(estimatetrend_json_file) as f:
        data = json.load(f)
    #print(d.keys())
    NoiseModel = data["NoiseModel"]
    print(basename, NoiseModel)
    data_row  = Noise_parameters_into_data(basename, chosen_noise)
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
noise_parameters_df.to_csv(paths.param_dir /"noise_parameters_all.csv", index=False)
noise_param_east_df.to_csv(paths.param_dir /"noise_parameters_east.csv", index=False)
noise_param_north_df.to_csv(paths.param_dir /"noise_parameters_north.csv", index=False)
noise_param_up_df.to_csv(paths.param_dir /"noise_parameters_up.csv", index=False)
    

##pick noise type for sythetic sites

# Build observed station noise-pattern table


noise_parameters_df["Station"] = (
    noise_parameters_df["Site"]
    .str[:-2]
)

station_lookup = {}

for station in noise_parameters_df["Station"].unique():

    try:
        east_params = noise_parameters_df[
            noise_parameters_df["Site"] == f"{station}_0"
        ].iloc[0]

        north_params = noise_parameters_df[
            noise_parameters_df["Site"] == f"{station}_1"
        ].iloc[0]

        up_params = noise_parameters_df[
            noise_parameters_df["Site"] == f"{station}_2"
        ].iloc[0]

        station_lookup[station] = {
            "East": east_params,
            "North": north_params,
            "Up": up_params
        }

    except IndexError:
        print(f"Skipping incomplete station {station}")


# Generate synthetic stations


synthetic_stations = []
synthetic_stations_anon = []

real_stations = list(station_lookup.keys())

for i in range(50):

    # Pick one real station and preserve all its ENU parameters
    real_station = np.random.choice(real_stations)

    east_params = station_lookup[real_station]["East"]
    north_params = station_lookup[real_station]["North"]
    up_params = station_lookup[real_station]["Up"]

    east_noise = east_params["Noise_Type"]
    north_noise = north_params["Noise_Type"]
    up_noise = up_params["Noise_Type"]

    east_params_anon = east_params.to_dict()
    east_params_anon["Site"] = f"FS{i+1:02d}_0"

    north_params_anon = north_params.to_dict()
    north_params_anon["Site"] = f"FS{i+1:02d}_1"

    up_params_anon = up_params.to_dict()
    up_params_anon["Site"] = f"FS{i+1:02d}_2"

    synthetic_stations.append({
        "Synthetic_Site": f"FS{i+1:02d}",

        "Source_Station": real_station,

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

synthetic_stations_df.to_csv(
    paths.sim_param_dir / "synthetic_station_noise_parameters.csv",
    index=False
)

synthetic_stations_anon_df.to_csv(
    paths.sim_param_dir / "synthetic_station_noise_anon_parameters.csv",
    index=False
)

synthetic_stations_anon_df = pd.DataFrame(synthetic_stations_anon)

print(synthetic_stations_df.head())


##now use params to build noise in hector