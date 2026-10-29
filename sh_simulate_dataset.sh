#!/usr/bin/env bash
set -euo pipefail # e exit on most errors, u unset variables as errors, o fail pipeline if comand fails


# ==============================================================================
#
# ==============================================================================

#master directory
master_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)

#analyse the sites, offsets and gaps data
./sh_analyse_real_data.sh

#use real data to simualte time series
./sh_simulate_dataset_dont_dont_reanalyse.sh



