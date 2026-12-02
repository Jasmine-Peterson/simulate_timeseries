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


mkdir -p "$master_obs_dir" "$master_hector_dir"

#make other directories
python3 "${master_dir}/paths.py"

#get real data
#python3 "${master_dir}/get_real_data_from_NGL_convert_mom.py"

#run hector analysis for all noise_list for sites
    for file in ${master_obs_dir}/*.mom; do
        site=$(basename "$file" .mom)

        for item in ${NOISE_LIST[@]}; do
        ./sh_full_analysis.sh $site $item
        done
    done


#make spectral plot for all noise types per site_direction
echo "plot spectral density plot for each site"
python3 "${master_dir}/make_group_spectral_plot.py" 

#get the noise params ready to simulate noise
echo "get parameters for nosie simulation"
python3 "${master_dir}/get_params_for_simulating.py" 

#get velocity and seasonals parameters
echo "get velocity and constant seasonal parameters"
python3 "${master_dir}/get_vel_seas_params.py" 

#get and prune offset and gap data. also sets distributions and histograms
echo "get the offset and gap data and prune as needed. Also setting distributions and plotting histograms"
python3 "${master_dir}/get_prune_offsets_gaps.py" 







