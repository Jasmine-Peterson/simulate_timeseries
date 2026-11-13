#!/usr/bin/env bash
set -euo pipefail # e exit on most errors, u unset variables as errors, o fail pipeline if comand fails

# ==============================================================================
# HECTOR single-noise pipeline:
#   removeoutliers -> estimatetrend -> estimatespectrum -> modelspectrum -> plot
#
# Usage:
#   ./sh_noise_analysis.sh datafile_basename noise_type  
#
# Example:
#   ./sh_noise_analysis.sh cHOB2_east flwn
# ==============================================================================


#Error message for if not called correctly
if [[ $# -ne 2 ]]; then
  cat <<'EOF'
====================================================================================
Usage:
  ./sh_noise_analysis.sh datafile_basename noise_type> 

Examples:
  ./sh_noise_analysis.sh GA_cHOB2_east plwn 
  ./sh_noise_analysis.sh GA_cHOB2_east ggmwn 
====================================================================================
EOF
  exit 1
fi

#plwn pl wn ggm ggmwn ar1

#set up 

master_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)

#hector files run in real_data/data_analysis
data_analysis_dir="${master_dir}/real_data/data_analysis"

#All directories
master_obs_dir="${data_analysis_dir}/master_obs_files"
master_hector_dir="${data_analysis_dir}/hector_runs"

noise_summary_dir="${master_dir}/real_data/summaries/site_parameter_summaries"


DATAFILE_BASE="$1"  #this is the 1st entry after ./sh... the file basename
NOISE="$(echo "$2" | tr '[:lower:]' '[:upper:]')"      #this is the 2nd entry after ./sh... the noise type # e.g., plwn, ggmwn, wn, ar1, ...)
DATAFILE="${DATAFILE_BASE}_${NOISE}"               # the name for the generated files, basename_noise
MOM_FILE="${DATAFILE}.mom"      # full filename
SUMMARY_FILE="${noise_summary_dir}/${DATAFILE_BASE}_summary.csv"




#noise types to fullname
case "${NOISE}" in
  "PLWN")
    NOISE_TYPE="Powerlaw White"
  ;;
  "FNWN")
    NOISE_TYPE="Flicker White"
  ;;
  "AR1")
    NOISE_TYPE="ARMA"
    ARP=1
    MAQ=0
  ;;
  "AR3")
    NOISE_TYPE="ARMA"
    ARP=3
    MAQ=0
  ;;
  "AR5")
    NOISE_TYPE="ARMA"
    ARP=5
    MAQ=0
  ;;
  "ARFI11" )
    NOISE_TYPE="ARFIMA"
    ARP=1
    MAQ=1
  ;;
  "GGM" )
    NOISE_TYPE="GGM"
  ;;
  "GGMWN" )
    NOISE_TYPE="GGM White"
  ;;
  "PL" )
    NOISE_TYPE="Powerlaw"
  ;;
  "RW" )
    NOISE_TYPE="RandomWalk"
  ;;
  "WN" )
    NOISE_TYPE="White"
  ;;
  "FN")
    NOISE_TYPE="Flicker"
  ;;
  "WNFN")
    NOISE_TYPE="White Flicker"
  ;;
  * )
    echo "ERROR: Unsupported noise type '$NOISE'." >&2
    echo "Supported: plwn, fnwn, ar1, ar3, ar5, arfi11, rw, pl, plwn, ggm, ggmwn, pl, rw, wn, fn" >&2
esac

# Output layout
run_dir="${master_hector_dir}/${DATAFILE}"
obs_dir="${run_dir}/obs_files"
pre_dir="${run_dir}/pre_files"
mom_dir="${run_dir}/mom_files"
log_dir="${run_dir}/logs"
fig_dir="${run_dir}/figures"

mkdir -p "$obs_dir" "$pre_dir" "$mom_dir" "$log_dir" "$fig_dir" 
cd "$run_dir" 


# GNU sed (more checks)
SED_INPLACE=(sed -i)

need_cmd() { command -v "$1" >/dev/null 2>&1 || { echo "ERROR: '$1' not found in PATH."; exit 1; }; }
for c in removeoutliers estimatetrend estimatespectrum modelspectrum gnuplot; do need_cmd "$c"; done


# Check input exists and link into run, and prevent rewriting if already exisits
OBS_MASTER_FILE="${master_obs_dir}/${DATAFILE_BASE}.mom"

if [[ ! -f "$OBS_MASTER_FILE" ]]; then
    echo "ERROR: Cannot find ${OBS_MASTER_FILE}"
    exit 1
fi

ln -sf "$OBS_MASTER_FILE" "${obs_dir}/${MOM_FILE}"


#Control Files creation code
python3 "${master_dir}/create_ctl_files.py" \
    "${DATAFILE}" \
    "${NOISE}"
 

##extractions for modelspectrum input
extract_freqs_from_log() {
  # $1: log file (estimatespectrum_noise.log)
  local logf="${1:?extract_freqs_from_log: missing log file argument}"
  local f0 f1
  f0=$(awk '/freq0/{print $2; exit}' "$logf" | tr -d '[:space:]')
  f1=$(awk '/freq1/{print $2; exit}' "$logf" | tr -d '[:space:]')
  echo "${f0:-0} ${f1:-0.5}"
}

#extract the fraction of a given noise
extract_fraction() {
  # $1 = file, $2 = section name
  awk -v sec="$2" '
    BEGIN { inside=0; sec_l=tolower(sec) }
    {
      line_l = tolower($0)
    }
    line_l ~ "^"sec_l":" { inside=1; next }
    inside && line_l ~ /fraction[[:space:]]*=/ { print $3; exit }
    inside && NF==0 { exit }
  ' "$1"
}


#Extracts the parameter value of d
extract_d() {
  # $1 = file, $2 = section name
  awk -v sec="$2" '
    BEGIN { inside=0; sec_l=tolower(sec) }
    {
      line_l = tolower($0)
    }
    line_l ~ "^"sec_l":" { inside=1; next }
    inside && line_l ~ /^[[:space:]]*d[[:space:]]*=/ { print $3; exit }
    inside && NF==0 { exit }
  ' "$1"
}


#etract 1-phi (GGM)
extract_phi() {
  # $1 = file
awk '
    {
      line_l = tolower($0)
    }
    line_l ~ /^[[:space:]]*1-phi[[:space:]]*=/ {
      print $3
      exit
    }
  ' "$1"
}


#extracts the standard deviation of the driving noise
extract_std() {
  awk -F': *' '
    tolower($0) ~ "^std of the driving noise:" { print $2; exit }
  ' "$1"
}


#ARMA and ARFIMA 
extract_ar_coeffs() {
  # $1 = estimatetrend log file
  if [[ "$NOISE_TYPE" == "ARMA" ]]; then
  awk '
    BEGIN { inside=0 }
    tolower($0) ~ "^arma:" { inside=1; next }
    inside && tolower($0) ~ /^[[:space:]]*ar\[[0-9]+\][[:space:]]*=/ {
      print $3
    }
    inside && NF==0 { exit }
  ' "$1"
  elif [[ "$NOISE_TYPE" == "ARFIMA" ]]; then
  awk '
    BEGIN { inside=0 }
    tolower($0) ~ "^arfima:" { inside=1; next }
    inside && tolower($0) ~ /^[[:space:]]*ar\[[0-9]+\][[:space:]]*=/ {
      print $3
    }
    inside && NF==0 { exit }
  ' "$1"
  fi
}



extract_ma_coeffs() {
  # $1 = estimatetrend log file
  awk '
    BEGIN { inside=0 }
    tolower($0) ~ "^arfima:" { inside=1; next }
    inside && tolower($0) ~ /^[[:space:]]*ma\[[0-9]+\][[:space:]]*=/ {
      print $3
    }
    inside && NF==0 { exit }
  ' "$1"
}

#likelihood value and noise model stats

extract_Likelihood_value_stats() {
  # $1 = estimatetrend log file
  awk '
    /^Likelihood value/ {flag=1}
    /^Noise models/     {flag=0}
    flag
  ' "$1"
}

extract_Noise_model_stats() {
  # $1= estimatetrend log file
  awk '
    /^Noise models/              {flag=1}
    /^STD of the driving noise/  {flag=0}
    flag
  ' "$1"
}

append_summary_csv_header() {
  local summary_csv="$1"
  if [[ ! -f "$summary_csv" ]]; then
    echo "datafile,run_label,noise,trend,trend_sigma,AIC,BIC,loglik,driving_noise,sampling,param_summary,figure" > "$summary_csv"
  fi
}
append_summary_csv_row() {
  local summary_csv="$1" noise_disp="$2" trend="$3" trend_sigma="$4" aic="$5" bic="$6" loglik="$7" driving_noise="$8" sampling="$9" params="${10}" fig="${11}"
  printf "%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s\n" \
    "$DATAFILE" "$noise_disp" "$trend" "$trend_sigma" "$aic" "$bic" "$loglik" "$driving_noise" "$sampling" "$params" "$fig" \
    >> "$summary_csv"
}

#pipeline
echo "==> RUN DIR: $run_dir"
echo "==> INPUT :  ${MOM_FILE}"
echo "==> NOISE :  ${NOISE}"

summary_csv="${run_dir}/summary_${DATAFILE}.csv"
append_summary_csv_header "$summary_csv"

# step 1) removeoutliers
echo "Running removeoutliers (${NOISE})..."
removeoutliers > "${log_dir}/removeoutliers_${NOISE}.log" 2>&1 || {
  echo "removeoutliers failed for ${NOISE}"
  tail -n 120 "${log_dir}/removeoutliers_${NOISE}.log" || true
  exit 1
}

# step 2) estimatetrend
echo "Running estimatetrend (${NOISE})..."
estimatetrend > "${log_dir}/estimatetrend_${NOISE}.log" 2>&1 || {
  echo "estimatetrend failed for ${NOISE}"
  tail -n 120 "${log_dir}/estimatetrend_${NOISE}.log" || true
  exit 1
}

#step 3) estimatespectrum
echo "Running estimatespectrum (${NOISE})..."
estimatespectrum > "${log_dir}/estimatespectrum_${NOISE}.log" 2>&1 || {
  echo "estimatespectrum failed for ${NOISE}"
  tail -n 120 "${log_dir}/estimatespectrum_${NOISE}.log" || true
  exit 1
}

#step 4) modelspectrum
echo "Running modelspectrum (${NOISE})..."

trend_log="${log_dir}/estimatetrend_${NOISE}.log"

#extract values for modelspectrum
#std of driving noise
STD="$(extract_std "$trend_log")"

############update this to extract from file later###############
SAMPLING=24 #hours

#values for modelspectrum input set up
MODEL_INPUTS=()
MODEL_INPUTS+=("$STD")
MODEL_INPUTS+=("$SAMPLING")

#noise paramerters
mapfile -t NOISE_MODELS < <(
  awk '/^[0-9]+\)/ {print $2}' "$trend_log"
)
#noise fractions
for j in "${NOISE_MODELS[@]}"; do
  FRACTION="$(extract_fraction  "$trend_log" "$j")"
  MODEL_INPUTS+=("$FRACTION")
done

#Noise specific paramters
for j in "${NOISE_MODELS[@]}"; do
  case "$j" in
    Powerlaw)
      MODEL_INPUTS+=("$(extract_d "$trend_log" "Powerlaw")")
      ;;

    GGM)
      MODEL_INPUTS+=("$(extract_d "$trend_log" "GGM")")
      #MODEL_INPUTS+=("$(extract_phi "$trend_log")")
      ;;

    ARMA)       
      # AR coefficients
      mapfile -t AR_COEFFS < <(extract_ar_coeffs "$trend_log")

      for ((i=0; i<ARP; i++)); do
        MODEL_INPUTS+=("${AR_COEFFS[i]}")
      done
      MODEL_INPUTS+=("$(extract_d "$trend_log" "ARMA")")
      ;;

    ARFIMA)
      # AR coefficients
      mapfile -t AR_COEFFS < <(extract_ar_coeffs "$trend_log")

      for ((i=0; i<ARP; i++)); do
        MODEL_INPUTS+=("${AR_COEFFS[i]}")
      done

      # MA coefficients
      mapfile -t MA_COEFFS < <(extract_ma_coeffs "$trend_log")

      for ((i=0; i<MAQ; i++)); do
        MODEL_INPUTS+=("${MA_COEFFS[i]}")
      done
      MODEL_INPUTS+=("$(extract_d "$trend_log" "ARFIMA")")
      ;;

    Flicker|White|RandomWalk)
      # no parameters required
      ;;

    *)
      echo "ERROR: Unknown noise model '$j'" >&2
      exit 1
      ;;

    esac
  done

#extract freq0 and freq0
freqs="$(extract_freqs_from_log "${log_dir}/estimatespectrum_${NOISE}.log")"
read -r FREQ_0 FREQ_1 <<< "$freqs"

MODEL_INPUTS+=("2" "$FREQ_0" "$FREQ_1")

# ---- run modelspectrum non-interactively ----
printf '%s\n' "${MODEL_INPUTS[@]}" \
| modelspectrum > "${log_dir}/modelspectrum_${NOISE}.log" 2>&1 || {
  echo "modelspectrum failed for ${NOISE}"
  tail -n 120 "${log_dir}/modelspectrum_${NOISE}.log"
  exit 1
}


##summary step

DATAFILE_LONG=${DATAFILE_BASE//_/ }

extract_Likelihood_value_stats ${trend_log} \
  > "${log_dir}/likelihood.dat"

extract_Noise_model_stats ${trend_log} \
  > "${log_dir}/noise.dat"

#from estimatetrend.json
N=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["N"])')
gap_percentage=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["gap_percentage"])')
LOGLIK=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["ln_L"])')
AIC=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["AIC"])')
BIC=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["BIC"])')
RMLE=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["RMLE"])')
ln_det_I=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["ln_det_I"])')
ln_det_HH=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["ln_det_HH"])')
#NoiseModel=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["NoiseModel"])')

driving_noise=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["driving_noise"])')
trend=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["trend"])')
trend_sigma=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["trend_sigma"])')
cos_annual=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["cos_365.250"])')
cos_annual_sigma=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["cos_365.250_sigma"])')
sin_annual=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["sin_365.250"])')
sin_annual_sigma=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["sin_365.250_sigma"])')
cos_semi=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["cos_182.625"])')
cos_semi_sigma=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["cos_182.625_sigma"])')
sin_semi=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["sin_182.625"])')
sin_semi_sigma=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["sin_182.625_sigma"])')
pha_annual=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["pha_365.250"])')
pha_annual_sigma=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["pha_365.250_sigma"])')
pha_semi=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["pha_182.625"])')
pha_semi_sigma=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["pha_182.625_sigma"])')
amp_annual=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["amp_365.250"])')
amp_annual_sigma=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["amp_365.250_sigma"])')
amp_semi=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["amp_182.625"])')
amp_semi_sigma=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["amp_182.625_sigma"])')
jumps_epochs=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["jumps_epochs"])')
jumps_sizes=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["jumps_sizes"])')
jumps_sigmas=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["jumps_sigmas"])')

NoiseModel=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(" ".join(d["NoiseModel"].keys()))')
#NoiseParameters=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(json.dumps(d["NoiseModel"]))')

bias=$(awk '
  /^bias[[:space:]]*:/ {
    for (i=1;i<=NF;i++)
      if ($i=="+" || $i=="+/-") {
        print $(i-1)
        exit
      }
  }
' "$trend_log")
bias_sigma=$(awk '
  /^bias[[:space:]]*:/ {
    for (i=1;i<=NF;i++)
      if ($i=="+/-") {
        print $(i+1)
        exit
      }
  }
' "$trend_log")
bias_date=$(awk '
  /^bias[[:space:]]*:/ {
    line=$0
    sub(/^.*\(at[[:space:]]*/, "", line)
    sub(/\).*/, "", line)
    gsub(/,/, "", line)
    print line
    exit
  }
' "$trend_log")
#bias=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["bias"])')
#bias_sigma=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["bias_sigma"])')
#bias_date=$(python3 -c 'import json; d=json.load(open("estimatetrend.json")); print(d["bias_date"])')

## summary step
if [[ ! -f "$SUMMARY_FILE" ]]; then
    echo "noise,AIC,BIC,loglik,trend,trend_sigma,bias,bias_sigma,bias_date,annual_sin,annual_sin_sigma,annual_cos,annual_cos_sigma,semi_sin,semi_sin_sigma,semi_cos,semi_cos_sigma,driving_noise,NoiseModel" > "$SUMMARY_FILE"
fi

tmpfile=$(mktemp)

# keep header
head -n 1 "$SUMMARY_FILE" > "$tmpfile"

# keep all rows except this noise model
tail -n +2 "$SUMMARY_FILE" | awk -F',' -v noise="$NOISE" '$1 != noise' >> "$tmpfile"

# append updated row
printf "%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s\n" \
    "$NOISE" \
    "$AIC" \
    "$BIC" \
    "$LOGLIK" \
    "$trend" \
    "$trend_sigma" \
    "$bias" \
    "$bias_sigma" \
    "$bias_date" \
    "$sin_annual" \
    "$sin_annual_sigma" \
    "$cos_annual" \
    "$cos_annual_sigma" \
    "$sin_semi" \
    "$sin_semi_sigma" \
    "$cos_semi" \
    "$cos_semi_sigma" \
    "$driving_noise" \
    "$NoiseModel" \
>> "$tmpfile"

mv "$tmpfile" "$SUMMARY_FILE"


#step 5) plots

#For plots

# #python
# python3 ${master_dir}/Detrend.py \
#   "$DATAFILE" \
#   --trend "$trend" \
#   --bias "$bias" \
#   --bias-date "$bias_date"

# DETREND_FILE="${DATAFILE}_detrended.mom"

# #python
# python3 ${master_dir}/Recreate_Trend.py \
#   "$DATAFILE" \
#   --trend "$trend" \
#   --bias "$bias" \
#   --C "$C" \
#   --S "$S" 
  

# RECREATED_TREND_FILE="${DATAFILE}_recreated_trend.mom"


#plot 3 graphs in one plot.
gnuplot << EOF
set terminal pngcairo  size 1400,1800 enhanced font 'Helvetica, 16'
set output "${fig_dir}/${DATAFILE}_triple_plot.png"
set xlabel "Years"
set ylabel "Displacement (mm)"
set xtics nomirror;
set xtics autofreq;
set ytics nomirror;
set ytics autofreq;
set grid
set nokey;
set pointsize 0.4;
set bar 0.5;
set key bottom right


set multiplot layout 3, 1 columns \
  margins 0.10,0.98,0.06,0.97 \
  spacing 0.02,0.08 \
  rowsfirst title "${DATAFILE_LONG^} ${NOISE_TYPE}" noenhanced font 'Helvetica, 20';

set style line 1 lt 1 lw 3 pt 7 linecolor rgb "#a6cee3"
set style line 2 lt 1 lw 3 pt 7 linecolor rgb "red"

plot \
"${mom_dir}/${MOM_FILE}" u ((column(1)-51544)/365.25+2000):2 w p linecolor rgb "blue" title "Outliers Removed", \
"${mom_dir}/${MOM_FILE}" u ((column(1)-51544)/365.25+2000):3 w l ls 2 title "Trend"

plot  \
"${mom_dir}/${MOM_FILE}" u ((column(1)-51544)/365.25+2000):(column(2)-column(3)) w p linecolor rgb "blue" title "Residuals"



set xlabel "Freqency (cpy)"
set ylabel "Power (mm^2/cpy)"
set logscale xy
set format y '10^{%T}';
set format x '10^{%T}';
set logscale xy;

set format y '10^{%T}';
set format x '10^{%T}';
set pointsize 1;
set xrange[*:200];
set yrange[*:*];
s=31557600.0;
set style line 1 lt 1 lw 3 pt 7 linecolor rgb "#a6cee3"
set style line 2 lt 1 lw 3 pt 7 linecolor rgb "red"
set label 1 system("cat ${log_dir}/noise.dat") \
  at graph 0.02, 0.5 \
  left front \
  noenhanced \
  font 'Monospace,11'

set label 2 system("cat ${log_dir}/likelihood.dat") \
  at graph 0.35, 0.4 \
  left \
  front \
  noenhanced \
  font "Monospace,11"

plot \
	"${run_dir}/estimatespectrum.out" u (column(1)*s):(column(2)/s) w p ls 1 title "Spectrum estimate",\
	"${run_dir}/modelspectrum.out"    u (column(1)*s):(column(2)/s) w l ls 2 title "Spectrum Model"


unset multiplot

unset output 

EOF




#gnuplot << EOF


# #data and trend, residuals, detrended.
# gnuplot << EOF
# set terminal pngcairo  size 1400,1800 enhanced font 'Helvetica, 16'
# set output "${fig_dir}/${DATAFILE}_residuals_detrended.png"
# set xlabel "Years"
# set ylabel "Displacement (mm)"
# set xtics nomirror;
# set xtics autofreq;
# set ytics nomirror;
# set ytics autofreq;
# set grid
# set nokey;
# set pointsize 0.4;
# set bar 0.5;
# set key bottom right


# set multiplot layout 3, 1 columns \
#   margins 0.10,0.98,0.06,0.97 \
#   spacing 0.02,0.08 \
#   rowsfirst title "${DATAFILE_LONG^} ${NOISE_TYPE}" noenhanced font 'Helvetica, 20';

# set style line 1 lt 1 lw 3 pt 7 linecolor rgb "#a6cee3"
# set style line 2 lt 1 lw 3 pt 7 linecolor rgb "red"

# plot \
# "${pre_dir}/${MOM_FILE}" u ((column(1)-51544)/365.25+2000):2 w p linecolor rgb "blue" title "Outliers Removed", \
# "${mom_dir}/${MOM_FILE}" u ((column(1)-51544)/365.25+2000):3 w l ls 2 title "Trend"

# plot  \
# "${mom_dir}/${MOM_FILE}" u ((column(1)-51544)/365.25+2000):(column(2)-column(3)) w p linecolor rgb "blue" title "Residuals"

# plot  \
# "${mom_dir}/${DETREND_FILE}" u ((column(1)-51544)/365.25+2000):2 w p lc rgb '#00aa00' title "Detrended"





# unset multiplot

# unset output 

# EOF


#
##plot 1 simulated data, removed outliers, trend
#gnuplot << EOF
#set terminal pngcairo
#set output "${fig_dir}/${DATAFILE}_everything_plot.png"
#
#set title "${DATAFILE}"
#set xlabel "Year"
#set ylabel "m"
#
#plot \
#"${obs_dir}/${MOM_FILE}" u ((column(1)-51544)/365.25+2000):2 w p title "Simulated Data", \
#"${pre_dir}/${MOM_FILE}" u ((column(1)-51544)/365.25+2000):2 w p title "Outliers Removed", \
#"${mom_dir}/${MOM_FILE}" u ((column(1)-51544)/365.25+2000):3 w l lw 2 title "Trend"
#
#unset output 
#EOF
#
#echo "created ${DATAFILE}_everything_plot.png"
#
##plot 2) ploting the simulated data after the outliers are removed and the trend
#gnuplot << EOF
#set terminal pngcairo
#set output "${fig_dir}/${DATAFILE}_nooutlierstrend_plot.png"
#
#set title "${DATAFILE}"
#set xlabel "Year"
#set ylabel "m"
#
#plot \
#"${pre_dir}/${MOM_FILE}" u ((column(1)-51544)/365.25+2000):2 w p title "Outliers Removed", \
#"${mom_dir}/${MOM_FILE}" u ((column(1)-51544)/365.25+2000):3 w l lw 2 title "Trend"
#
#unset output 
#EOF
#
#echo "created ${DATAFILE}_nooutlierstrend_plot.png"
#
##spectral plot
#gnuplot << EOF
#set terminal pngcairo
#set output "${fig_dir}/${DATAFILE}_spectral_plot.png"
#
#set title "${DATAFILE} spectral plot"
#set xlabel "Freqency (cpy)"
#set ylabel "Power (mm^2/cpy)"
#set logscale xy
#set format y '10^{%T}';
#set format x '10^{%T}';
#set xtics nomirror;
#set xtics autofreq;
#set ytics nomirror;
#set ytics autofreq;
#set logscale xy;
#
#set format y '10^{%T}';
#set format x '10^{%T}';
#set pointsize 1;
#set xrange[*:200];
#set yrange[*:*];
#s=31557600.0;
#set style line 1 lt 1 lw 3 pt 7 linecolor rgb "#a6cee3"
#set style line 2 lt 1 lw 3 pt 7 linecolor rgb "red"
#
#plot \
#	"${run_dir}/estimatespectrum.out" u (column(1)*s):(column(2)/s) w p ls 1 title "Spectrum estimate",\
#	"${run_dir}/modelspectrum.out"    u (column(1)*s):(column(2)/s) w l ls 2 title "Spectrum Model"
#unset output 
#EOF
#
#echo "created ${DATAFILE}_spectral_plot.png"