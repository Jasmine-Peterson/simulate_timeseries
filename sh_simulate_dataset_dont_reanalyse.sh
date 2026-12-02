#!/usr/bin/env bash
set -euo pipefail # e exit on most errors, u unset variables as errors, o fail pipeline if comand fails


# ==============================================================================
# HECTOR masterscript pipeline:
#   make key directories 
#   set noises to run 
#   analyse sites with HECTOR (differnt script)
#       [make control files --> removeoutliers --> estimatetrend -->estimatespectrum --> modelspectrum]
#   
# Usage:
#   ./sh_simulate_dataset.sh
#
# Example:
#   ./sh_simulate_dataset.sh
# ==============================================================================

#plwn pl wn ggm ggmwn 
NOISE_LIST=(plwn pl ggm ggmwn wn)

#set up directories
master_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)

#hector files run in real_data/data_analysis
data_analysis_dir="${master_dir}/real_data/data_analysis"

#All directories
master_obs_dir="${data_analysis_dir}/master_obs_files"
master_hector_dir="${data_analysis_dir}/hector_runs"

sim_params_dir="${master_dir}/simulated_data/simulated_parameters"


#simulate the noise 
echo "----------simulating noise----------"
./sh_simulate_noise_sites.sh "${sim_params_dir}/synthetic_station_noise_anon_parameters.csv"

#simulated noise for direction to one site file
echo "----------Combine the .mom files into a csv----------"
python3 "${master_dir}/combine_direction_files_for_sim_noise.py" 

#get tvs seasonal params
echo "---------- get time varying seasonal parameters ----------"
python3  "${master_dir}/make_time_var_seas_params.py"

#make tvs seasonals
echo "---------- Make time varying seasonals ----------"
python3 "${master_dir}/make_time_variable_seasonals.py" 

#add tvs seasonals to simulated nosie
echo "---------- Add time varying seasonals to simulated noise----------"
python3 "${master_dir}/add_variable_seasonals.py" 

#add velocity 
echo "---------- Add velocities noise simulated noise ----------"
python3 "${master_dir}/add_vel_to_simulated_noise.py" 

#add offsets and gaps
python3 "${master_dir}/add_offsets_gaps.py"



