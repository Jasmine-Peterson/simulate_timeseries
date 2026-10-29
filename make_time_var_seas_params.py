import paths as paths
import pandas as pd
import random


const_seas_file = paths.sim_param_dir/"synthetic_seasonals_parameters.csv"

# first we define the calibrated Klos parameters
sigma_annual_values = [
    0.01,
    0.02,
    0.03,
    0.05,
    0.07,
    0.10,
    0.15,
    0.20,
]

sigma_semiannual_values = [
    0.01,
    0.02,
    0.03,
    0.05,
    0.07,
    0.10,
    0.15,
    0.20,
]

num_sigmas = len(sigma_annual_values)

# read in the constant cos and sin coeffs
const_seas_df = pd.read_csv(const_seas_file)

sites = const_seas_df["Synthetic_Site"]
# East
E_a_cos = const_seas_df["E_annual_cos"]
E_a_sin = const_seas_df["E_annual_sin"]
E_sa_cos = const_seas_df["E_semi_cos"]
E_sa_sin = const_seas_df["E_semi_sin"]

# North
N_a_cos = const_seas_df["N_annual_cos"]
N_a_sin = const_seas_df["N_annual_sin"]
N_sa_cos = const_seas_df["N_semi_cos"]
N_sa_sin = const_seas_df["N_semi_sin"]

# Up
U_a_cos = const_seas_df["U_annual_cos"]
U_a_sin = const_seas_df["U_annual_sin"]
U_sa_cos = const_seas_df["U_semi_cos"]
U_sa_sin = const_seas_df["U_semi_sin"]

rows = []
for i in range(len(sites)):
    site = sites[i]
    name = f"{site}_E"
    rand_sig = random.randrange(num_sigmas) #random value in range of sig values
    row = [name, E_a_cos[i], E_a_sin[i], sigma_annual_values[rand_sig], E_sa_cos[i], E_sa_sin[i], sigma_semiannual_values[rand_sig] ]
    rows.append(row)

    name = f"{site}_N"  
    rand_sig  = random.randrange(num_sigmas)#random value in range of sig values
    row = [name, N_a_cos[i], N_a_sin[i], sigma_annual_values[rand_sig], N_sa_cos[i], N_sa_sin[i], sigma_semiannual_values[rand_sig] ]
    rows.append(row)

    name = f"{site}_U"
    rand_sig = random.randrange(num_sigmas)#random value in range of sig values
    row = [name, U_a_cos[i], U_a_sin[i], sigma_annual_values[rand_sig], U_sa_cos[i], U_sa_sin[i], sigma_semiannual_values[rand_sig] ]
    rows.append(row)

tvs_params_df =pd.DataFrame(rows, columns=[
        "Site",
        "A_annual",
        "B_annual",
        "sigma_annual",
        "A_semiannual",
        "B_semiannual",
        "sigma_semiannual",
    ])
tvs_params_df.to_csv(
    paths.sim_param_dir/"tvs_params.csv",
    index=False
)
