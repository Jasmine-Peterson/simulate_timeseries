import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pathlib as pl
import json
import paths as paths

from datetime import datetime, timezone


np.random.seed(42)


# convert date dd/mm/yy HH:MM:SS to mjd
def date_to_mjd(date_string):
    dt = datetime.strptime(
        date_string,
        "%Y/%m/%d %H:%M:%S.%f"
    ).replace(tzinfo=timezone.utc)

    mjd_epoch = datetime(
        1858, 11, 17,
        tzinfo=timezone.utc
    )

    return (dt - mjd_epoch).total_seconds() / 86400.0

row_0= []
row_1= []
row_2 =[]

for summary_file in paths.param_sum_dir.glob("*.csv"):

    basename = summary_file.stem[:6]
    direction = basename[5]
    

    df = pd.read_csv(summary_file)

    min_BIC = df.iloc[0:,2].min()
    best_row= df.iloc[:,2].idxmin()
    best_noise = df.iloc[best_row,0]
    #print("For station", basename, "Best noise model:", best_noise)

    if direction == "0":
        row_0.append(df.iloc[best_row,:])
    elif direction =="1":
        row_1.append(df.iloc[best_row,:])
    elif direction =="2":
        row_2.append(df.iloc[best_row,:])
    else:
        print("Oops, somethings wrong with the direction or file")

vel_sea_0_params_df = pd.DataFrame(row_0)
vel_sea_1_params_df = pd.DataFrame(row_1)
vel_sea_2_params_df = pd.DataFrame(row_2)

vel_sea_params_group = [vel_sea_0_params_df, vel_sea_1_params_df, vel_sea_2_params_df]
pos=0
for i in vel_sea_params_group:
    i.to_csv(
    paths.param_dir / f"velocity_seasonals_{pos}_params.csv",
    index=False
    )   
    i["bias_date"] = (
        i["bias_date"]
        .apply(date_to_mjd)
    )    

    trend_name = f"trend_{direction}_params_df"
    trend_name = i[
        ["trend",
        "trend_sigma",
        "bias",
        "bias_sigma",
        "bias_date"
        ]
    ]    
    seas_name = f"seasonals_{direction}_params_df"
    seas_name =i[
        ["annual_sin",
        "annual_sin_sigma",
        "annual_cos",
        "annual_cos_sigma",
        "semi_sin",
        "semi_sin_sigma",
        "semi_cos",
        "semi_cos_sigma"
        ]
    ]
    trend_name.to_csv(
        paths.param_dir / f"velocity_{pos}_params.csv",
        index=False
        ) 
    seas_name.to_csv(
        paths.param_dir / f"seasonals_{pos}_params.csv",
        index=False
        )  
       
    pos +=1   

#velocities
trend_0_params_df= pd.read_csv(f"{paths.param_dir}/velocity_0_params.csv")
trend_1_params_df =pd.read_csv(f"{paths.param_dir}/velocity_1_params.csv")
trend_2_params_df= pd.read_csv(f"{paths.param_dir}/velocity_2_params.csv")

nrows = len(trend_0_params_df)
synthetic_rows  =[]
for j in range(200):

    idx = np.random.choice(nrows)

    east_trend = trend_0_params_df.iloc[idx,:]
    north_trend = trend_1_params_df.iloc[idx,:]
    up_trend = trend_2_params_df.iloc[idx,:]

    param_row = pd.concat(
    [
        east_trend.add_prefix("E_"),
        north_trend.add_prefix("N_"),
        up_trend.add_prefix("U_")
    ])
    param_row = pd.concat([
        pd.Series({"Synthetic_Site": f"T{j+1:03d}"}),
        param_row
    ])


    synthetic_rows.append(param_row)

synthetic_params_df = pd.DataFrame(synthetic_rows)

print(synthetic_params_df.head())
    
synthetic_params_df.to_csv(
    paths.sim_param_dir / "synthetic_velocity_parameters.csv",
    index=False
)

#seasonals
seas_0_params_df= pd.read_csv(f"{paths.param_dir}/seasonals_0_params.csv")
seas_1_params_df =pd.read_csv(f"{paths.param_dir}/seasonals_1_params.csv")
seas_2_params_df= pd.read_csv(f"{paths.param_dir}/seasonals_2_params.csv")

nrows = len(seas_0_params_df)
synthetic_rows  =[]
for j in range(200):

    idx = np.random.choice(nrows)

    east_seas = seas_0_params_df.iloc[idx,:]
    north_seas = seas_1_params_df.iloc[idx,:]
    up_seas = seas_2_params_df.iloc[idx,:]

    param_row = pd.concat(
    [
        east_seas.add_prefix("E_"),
        north_seas.add_prefix("N_"),
        up_seas.add_prefix("U_")
    ])
    param_row = pd.concat([
        pd.Series({"Synthetic_Site": f"T{j+1:03d}"}),
        param_row
    ])


    synthetic_rows.append(param_row)

synthetic_params_df = pd.DataFrame(synthetic_rows)

print(synthetic_params_df.head())
    
synthetic_params_df.to_csv(
    paths.sim_param_dir / "synthetic_seasonals_parameters.csv",
    index=False
)