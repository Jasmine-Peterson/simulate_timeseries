#!/usr/bin/env bash
set -euo pipefail # e exit on most errors, u unset variables as errors, o fail pipeline if comand fails


# ==============================================================================
# HECTOR  pipeline:
#
# Usage:
#   ./sh_simulate_noise_sites.sh filename_with_noise_data_forall_sites
#
# Example:
#   ./sh_simulate_noise_sites.sh ./noise_parameters/synthetic_station_noise_anon_parameters.csv
# ==============================================================================


#Error message for if not called correctly
if [[ $# -ne 1 ]]; then
  cat <<'EOF'
 ==============================================================================
HECTOR  pipeline:

Usage:
  ./sh_simulate_noise_sites.sh filename_with_noise_data_forall_sites

Example:
  ./sh_simulate_noise_sites.sh ./noise_parameters/synthetic_station_noise_anon_parameters.csv
==============================================================================

EOF
  exit 1
fi

CSV_FILE="$1"

#set up 
master_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)

sim_dir="${master_dir}/simulated_data"
sim_noise_dir="${sim_dir}/simulated_noise"
master_hector_dir="${sim_noise_dir}/hector_runs"


while IFS='|' read -r \
    SITE \
    DIRECTION \
    NOISE \
    SIGMA1 \
    D_PARAM \
    AR \
    MA \
    ONE_MINUS_PHI \
    KAPPA \
    FRAC1 \
    NOISE2 \
    SIGMA2 \
    FRAC2
do

    echo "-------Processing ${SITE} ${DIRECTION} ${NOISE}--------"

    LABEL="${SITE}_${DIRECTION}"

    run_dir="${master_hector_dir}/${LABEL}"
    sim_dir="${run_dir}/simulated_files"
    fig_dir="${run_dir}/figures"
    log_dir="${run_dir}/logs"

    mkdir -p "$run_dir" "$sim_dir" "$fig_dir" "$log_dir"

    cd "$run_dir"
    #Control Files creation code
    python3 "${master_dir}/create_simnoise_ctl_files.py" \
    "${LABEL}" \
    "${NOISE}" \
    "${sim_dir}" 

    case "$NOISE" in
        PL)      NOISE_TYPE="Powerlaw" ;;
        PLWN)    NOISE_TYPE="Powerlaw White" ;;
        GGM)     NOISE_TYPE="GGM" ;;
        GGMWN)   NOISE_TYPE="GGM White" ;;
        AR1|AR3|AR5) NOISE_TYPE="ARMA" ;;
        ARFI11)  NOISE_TYPE="ARFIMA" ;;
        WN)      NOISE_TYPE="White" ;;
        RW)      NOISE_TYPE="RandomWalk" ;;
        *)
            echo "Unknown noise: $NOISE"
            continue
        ;;
    esac
 

    
    # Build simulatenoise inputs, normally user input
    
    MODEL_INPUTS=()

    MODEL_INPUTS+=("$SIGMA1")

    [[ "$FRAC1" != "None" ]] && MODEL_INPUTS+=("$FRAC1")
    [[ "$FRAC2" != "None" ]] && MODEL_INPUTS+=("$FRAC2")

    case "$NOISE" in

        PL)
            MODEL_INPUTS+=("$D_PARAM")
        ;;

        PLWN)
            MODEL_INPUTS+=("$D_PARAM")
        ;;

        GGM)
            MODEL_INPUTS+=("$D_PARAM")
            MODEL_INPUTS+=("$ONE_MINUS_PHI")
        ;;

        GGMWN)
            MODEL_INPUTS+=("$D_PARAM")
            MODEL_INPUTS+=("$ONE_MINUS_PHI")
        ;;

        AR1|AR3|AR5)

            AR_CLEAN=$(echo "$AR" | tr -d '[]')

            read -ra AR_ARRAY <<< "$AR_CLEAN"

            for coeff in "${AR_ARRAY[@]}"
            do
                MODEL_INPUTS+=("$coeff")
            done

            MODEL_INPUTS+=("$D_PARAM")
        ;;

        ARFI11)

            AR_CLEAN=$(echo "$AR" | tr -d '[]')
            MA_CLEAN=$(echo "$MA" | tr -d '[]')

            read -ra AR_ARRAY <<< "$AR_CLEAN"
            read -ra MA_ARRAY <<< "$MA_CLEAN"

            for coeff in "${AR_ARRAY[@]}"
            do
                MODEL_INPUTS+=("$coeff")
            done

            for coeff in "${MA_ARRAY[@]}"
            do
                MODEL_INPUTS+=("$coeff")
            done

            MODEL_INPUTS+=("$D_PARAM")
        ;;

    esac

    #echo "Inputs:"
    #printf '%s\n' "${MODEL_INPUTS[@]}"

    # ---- run simulatenoise non-interactively ----
    echo "Running simulatenoise (${NOISE})..."
    printf '%s\n' "${MODEL_INPUTS[@]}" \
    | simulatenoise > "${log_dir}/simulatenoise_${NOISE}.log" 2>&1 || {
      echo "simulatenoise failed for ${NOISE}"
      tail -n 120 "${log_dir}/simulatenoise$_{NOISE}.log" || true
      exit 1
    }

done < <(
    python3 "${master_dir}/pull_noise_param_from_csv.py" "${CSV_FILE}"
)



