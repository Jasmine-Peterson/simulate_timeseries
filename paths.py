##paths.py, file with all direcotry locations 

import pathlib as pl

#location of the file this scipt is in
master_dir = pl.Path(__file__).resolve().parent

#main folders
data_dir = master_dir / "real_data"
sim_dir = master_dir / "simulated_data"
fig_dir = master_dir / "figures"
answ_dir = master_dir /"answer_key"




#sub folders
data_analysis_dir = data_dir/"data_analysis"
param_dir = data_dir/"parameters"
modfit_dir = data_dir/"modfit_files"
tenv3_dir = data_dir/"tenv3_files"
sum_dir = data_dir/"summaries"
off_gap_dir = data_dir/"offsets_and_gaps"


sim_param_dir = sim_dir/"simulated_parameters"
sim_noise_dir = sim_dir/"simulated_noise"
sim_seas_dir = sim_dir/"simulated_varying_seasonals"
sim_offset_dir = sim_dir/"simulated_offsets"
sim_gaps_dir = sim_dir/"simulated_gaps"
sim_ts_dir = sim_dir/"simulated_timeseries"
sim_sum_dir = sim_dir/"simulated_summaries"

PSD_real_dir = fig_dir/"real_site_combined_spectral_plots"
best_noise_fig_dir= fig_dir/"best_noise_model_for_site_plot"
dist_fig_dir = fig_dir/"distribution_figures"
ts_fig_dir = fig_dir/"timeseries_figures"

real_noise_dir = fig_dir/"real_noise_figure"

hector_run_dir = data_analysis_dir/"hector_runs"
master_obs_dir = data_analysis_dir/"master_obs_files"
best_noise_dir = data_analysis_dir/"best_noise_model_sites"

param_sum_dir = sum_dir/"site_parameter_summaries"

gap_sum_dir = sum_dir/"gap_summaries"
off_sum_dir = sum_dir/"offset_summaries"

bad_modfit_dir = off_gap_dir/"bad_modfit_files"
bad_tenv3_dir = off_gap_dir/"bad_tenv3_files"

sim_hector_run = sim_noise_dir/"hector_runs"
sim_noise_csv = sim_noise_dir/"simulated_noise_csv"

tvs_sims_dir = sim_seas_dir/"time_varying_seasonals_simulating"
tvs_done_dir = sim_seas_dir/"time_varying_seasonals_complete"
tvs_noise_dir = sim_seas_dir/"time_varying_seasonals_noise_added"

tvs_a_dir = tvs_sims_dir /"time_varying_seasonals_annual"
tvs_sa_dir = tvs_sims_dir/"time_varying_seasonals_semiannual"

ts_noise_vel_sea_dir = sim_ts_dir/"timeseries_with_noise_trend_seasonals"
ts_offsets_dir = sim_ts_dir/"timeseries_with_offsets"
final_ts_dir = sim_ts_dir/"final_dataset"




##make dirs
ALL_DIRS = [
    data_dir,
    sim_dir,
    fig_dir,
    answ_dir,

    data_analysis_dir,
    param_dir,
    modfit_dir,
    tenv3_dir,
    sum_dir,
    off_gap_dir,

    sim_param_dir,
    sim_noise_dir,
    sim_seas_dir,
    sim_offset_dir,
    sim_gaps_dir,
    sim_ts_dir,
    sim_sum_dir,

    PSD_real_dir,
    best_noise_fig_dir,
    dist_fig_dir,
    ts_fig_dir,

    real_noise_dir,

    hector_run_dir,
    master_obs_dir,
    best_noise_dir,

    param_sum_dir,
    gap_sum_dir,
    off_sum_dir,

    bad_modfit_dir,
    bad_tenv3_dir,

    sim_hector_run,
    sim_noise_csv,

    tvs_sims_dir,
    tvs_done_dir,
    tvs_noise_dir,

    tvs_a_dir,
    tvs_sa_dir,

    ts_noise_vel_sea_dir,
    ts_offsets_dir,
    final_ts_dir

]

for d in ALL_DIRS:
    d.mkdir(parents=True, exist_ok=True)