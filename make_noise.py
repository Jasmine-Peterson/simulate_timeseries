import paths
import sys
import numpy as np
import hector.simulatenoise as sn
import pandas as pd
import io
import subprocess
import ast
import re



sim_noise_params_df  = pd.read_csv(paths.sim_param_dir/"synthetic_station_noise_anon_parameters.csv")
out_dir = paths.sim_noise_csv

num_files = len(sim_noise_params_df["Synthetic_Site"])


def create_simulatenoise_ctl_file(name, noise, seed, run_dir):
    fp = open(run_dir/"simulatenoise.ctl","w")
    fp.write(f"SimulationDir              {run_dir}/\n")
    fp.write(f"SimulationLabel         {name}\n")
    fp.write("NumberOfSimulations            1\n")
    fp.write("NumberOfPoints           9132\n")
    fp.write(f"SamplingPeriod          1 \n")
    fp.write(f"NoiseModels           {noise}\n")
    fp.write("GGM_1mphi         6.9e-06\n")
    fp.write("TimeNoiseStart           1000\n")
    fp.write("PhysicalUnit              mm\n")
    fp.write("RepeatableNoise          yes\n")
    fp.write(f"RandomSeed          {seed}\n")
    fp.close()

def run_ctl_file(name, noise, seed, run_dir, model_inputs):

    create_simulatenoise_ctl_file(name, noise, seed, run_dir)

    print(f"Created simulatenoise control files for {name} {noise} {seed}")
    print(f"Model inputs: {model_inputs}")

    ctl = run_dir / "simulatenoise.ctl"
    subprocess.run(
    [
        sys.executable,
        "run_simulatenoise_noise.py",
        str(ctl)
    ],
    input="\n".join(map(str, model_inputs)) + "\n",
    text=True,
    check=True
)
def what_direction(direction):
    if direction == "E":
        return "East"
    elif direction == "N":
        return "North"
    elif direction == "U":
        return "Up"
    else:
        raise ValueError(f"Invalid step name: {direction}")
def what_direction_number(direction):
    if direction == "E":
        return 0
    elif direction == "N":
        return 1
    elif direction == "U":
        return 2
    else:
        raise ValueError(f"Invalid step name: {direction}")

def long_noise_name(noise):
    if noise == "PLWN":
        noise_name = "Powerlaw White"
    elif noise =="PL":
        noise_name = "Powerlaw"
    elif noise =="GGMWN":
        noise_name = "GGM White"
    elif noise =="GGM":
        noise_name = "GGM"
    elif noise =="WN":
        noise_name = "White"
    else:
        raise ValueError(f"{noise} is currently an undefined noise type, edit code and try agian")
        noise_name = "UNDEFINED"
    return noise_name

site_data = {}

i = 1
for idx, site in sim_noise_params_df.iterrows():
    site_name = site["Synthetic_Site"]


    for direction in ["E", "N", "U"]:

        direction_name = what_direction(direction)
        direction_number = what_direction_number(direction)

        noise = site[f"{direction_name}_Noise"]
        seed = i 


        #params before running
        direction_params = f"{direction_name}_Params"

        params_dict = ast.literal_eval(
            re.sub(r"\bnan\b", "None", site[f"{direction_name}_Params"])
        )       

        model_inputs =[]

        params_dict = ast.literal_eval(
            re.sub(r"\bnan\b", "None", site[f"{direction_name}_Params"])
        )

        noise_1 = params_dict["Noise_1"]
        sigma_1 = params_dict["Sigma_1"]

        noise_2 = params_dict["Noise_2"]
        sigma_2 = params_dict["Sigma_2"]

        d_param = params_dict["d"]
        kappa = params_dict["kappa"]
        one_minus_phi = params_dict["1-phi"]

        if noise in ["PLWN", "GGMWN"]:
            model_inputs = [kappa, sigma_1, sigma_2]

        elif noise in ["PL", "GGM"]:
            model_inputs = [kappa, sigma_1]

        elif noise == "WN":
            model_inputs = [sigma_1]

        else:
            raise ValueError(f"Unsupported noise type: {noise}")


        file_name = f"{site_name}_{direction_number}"
        run_dir = paths.sim_noise_dir / "hector_runs" /file_name
        run_dir.mkdir(parents=True, exist_ok=True)

        noise_name = long_noise_name(noise)  


        run_ctl_file(file_name, noise_name, seed, run_dir, model_inputs)
        i +=1

    ###add the sim noise files together for each site and save as csv
    #file name should look like SITE_num_0.mom
    east_file_name = paths.sim_noise_dir /"hector_runs"  / f"{site_name}_0/{site_name}_0_0.mom"
    north_file_name = paths.sim_noise_dir /"hector_runs"  / f"{site_name}_1/{site_name}_1_0.mom"
    up_file_name = paths.sim_noise_dir /"hector_runs"  / f"{site_name}_2/{site_name}_2_0.mom"

    east_file = pd.read_csv(east_file_name, sep=r"\s+", comment="#",header=None)
    north_file = pd.read_csv(north_file_name, sep=r"\s+", comment="#",header=None)
    up_file = pd.read_csv(up_file_name, sep=r"\s+", comment="#", header=None)


    out_df = pd.DataFrame({
        "MJD": east_file.iloc[:,0],
        "N": north_file.iloc[:,1],
        "E": east_file.iloc[:,1],
        "U": up_file.iloc[:,1]
    })
    outfile_name = f"{site_name}.csv"
    out_df.to_csv(
        paths.sim_noise_csv / outfile_name,
        index=False
    )
    
    print(
        f"Saved {outfile_name}"
    )




