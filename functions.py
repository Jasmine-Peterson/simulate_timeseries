import pathlib as pl
import pandas as pd
import numpy as np
import re
import matplotlib.pyplot as plt
import pathlib as pl
from datetime import datetime
import json as json
from scipy import stats

#Paths and files
master_dir = pl.Path.cwd()
offset_dir = master_dir/"Offsets"
master_fig_dir =master_dir/"figures"
all_offset_dir = offset_dir/"all_offsets"
modfit_dir = all_offset_dir/"modfit_files"
gaps_dir =master_dir/"Gaps"
dist_figs = master_fig_dir/"distribution_figures"
output_files_dir = gaps_dir/"real_sites_tenv3"
bad_dir = all_offset_dir/"bad_data"
bad_tenv3_dir = gaps_dir/"bad_data"



def decimal_year_to_mjd(decimal_year):
    year = int(decimal_year)
    frac = decimal_year - year

    start = datetime(year, 1, 1)
    end = datetime(year + 1, 1, 1)

    dt = start + (end - start) * frac

    mjd0 = datetime(1858, 11, 17)
    return (dt - mjd0).days

#funtion to get steps (offsets) data from the modfit file of a given site
def get_steps(modfit_file):

    steps = []

    with open(modfit_file) as f:
        lines = [line.strip() for line in f]

    i = 0

    while i < len(lines):

        m = re.match(r"Step:\s+\d+\s+([\d.]+)", lines[i])

        if m:

            decimal_year = float(m.group(1))

            east = re.search(
                r'([-+]?\d+\.\d+)\+/-\s*([-+]?\d+\.\d+)',
                lines[i+1]
            )

            north = re.search(
                r'([-+]?\d+\.\d+)\+/-\s*([-+]?\d+\.\d+)',
                lines[i+2]
            )

            up = re.search(
                r'([-+]?\d+\.\d+)\+/-\s*([-+]?\d+\.\d+)',
                lines[i+3]
            )

            steps.append({
                "Date": decimal_year,
                "MJD": decimal_year_to_mjd(decimal_year),
                "step_E": float(east.group(1)),
                "step_N": float(north.group(1)),
                "step_U": float(up.group(1)),
                "sigma_E": float(east.group(2)),
                "sigma_N": float(north.group(2)),
                "sigma_U": float(up.group(2)),
            })

            i += 4

        else:
            i += 1

    return steps

def get_vels(modfit_file):

    vels = []

    with open(modfit_file) as f:
        lines = [line.strip() for line in f]

    vel = {
        "Vel_E": np.nan,
        "Vel_N": np.nan,
        "Vel_U": np.nan,
        "Sigma_E": np.nan,
        "Sigma_N": np.nan,
        "Sigma_U": np.nan,
    }

    for line in lines:

        if line.startswith("Vel East"):

            m = re.search(
                r'([-+]?\d+\.\d+)\+/-\s*([-+]?\d+\.\d+)',
                line
            )

            if m:
                vel["Vel_E"] = float(m.group(1))
                vel["Sigma_E"] = float(m.group(2))

        elif line.startswith("Vel North"):

            m = re.search(
                r'([-+]?\d+\.\d+)\+/-\s*([-+]?\d+\.\d+)',
                line
            )

            if m:
                vel["Vel_N"] = float(m.group(1))
                vel["Sigma_N"] = float(m.group(2))

        elif line.startswith("Vel Up"):

            m = re.search(
                r'([-+]?\d+\.\d+)\+/-\s*([-+]?\d+\.\d+)',
                line
            )

            if m:
                vel["Vel_U"] = float(m.group(1))
                vel["Sigma_U"] = float(m.group(2))

    vels.append(vel)

    return vels

def clean_dist(dist):
    return {
        "name": dist.get("name", np.nan),
        "score": float(dist.get("score", np.nan)),
        "loc": float(dist.get("loc", np.nan)),
        "scale": float(dist.get("scale", np.nan)),
        "arg": list(dist.get("arg", [np.nan])),
        "n": float(dist.get("n", np.nan)),
        "p" : float(dist.get("p", np.nan)),

    }


def num_offsets(dist_file):
    #open json file dist_file "offset_distributions" and call "num_offsets"
    with open(dist_file, "r") as f:
        dists = json.load(f)

    num_dist = dists["num_offsets"]

    #parameters
    shape1 = num_dist['arg'][0]
    shape2 = num_dist['arg'][1]
    loc = num_dist['loc']
    scale =num_dist['scale']

    # get scipy distribution object from stored name
    dist = getattr(stats, num_dist["name"])

    num_steps = int(np.round(dist.rvs(shape1, shape2, loc=loc, scale=scale)))
    return num_steps


def offset_dist(num_offsets, site, dist_file):
    #open json file dist_file "offset_distributions" and call distributions
    with open(dist_file, "r") as f:
        dists = json.load(f)

    E_dist = dists["east"]
    N_dist = dists["north"]
    U_dist = dists["up"]

    # get scipy distribution object from stored name
    dist_E = getattr(stats, E_dist["name"])
    dist_N = getattr(stats, N_dist["name"])
    dist_U = getattr(stats, U_dist["name"])

    rows =[]



    for i in range(num_offsets):
        #North
        offset_size = dist_N.rvs(N_dist['arg'][0], loc = N_dist['loc'], scale = N_dist['scale'])
        offset_N = offset_size * np.random.choice([-1, 1])

        #East 
        offset_size = dist_E.rvs(E_dist['arg'][0], loc = E_dist['loc'], scale = E_dist['scale'])
        offset_E = offset_size * np.random.choice([-1, 1])

        #Up
        offset_size = dist_U.rvs(U_dist['arg'][0], loc = U_dist['loc'], scale = U_dist['scale'])
        offset_U = offset_size * np.random.choice([-1, 1])

        rows.append({
            "Site": site,
            "Offset_Number": i + 1,
            "Offset_N": round(offset_N, 6),
            "Offset_E": round(offset_E, 6),
            "Offset_U": round(offset_U, 6)
        })
        i +=1
    df = pd.DataFrame(rows)
    return df

def num_of_gaps(dist_file):
    #open json file dist_file "offset_distributions" and call "num_offsets"
    with open(dist_file, "r") as f:
        dists = json.load(f)

    num_gaps = dists["num_gaps"]

    #parameters
    shape= num_gaps['arg'][0]
    loc = num_gaps['loc']
    scale =num_gaps['scale']

    # get scipy distribution object from stored name
    dist = getattr(stats, num_gaps["name"])

    num_of_gaps = int(np.round(dist.rvs(shape, loc=loc, scale=scale)))
    return num_of_gaps

def size_of_gaps(num_of_gaps, dist_file):

    #open json file dist_file "offset_distributions" and call "num_offsets"
    with open(dist_file, "r") as f:
        dists = json.load(f)

    gap_size = dists["gap_size"]

    
    # get scipy distribution object from stored name
    dist = getattr(stats, gap_size["name"])
    
    shape1 = gap_size['arg'][0]
    shape2 = gap_size['arg'][1]
    loc = gap_size['loc']
    scale =gap_size['scale']

    size_of_gaps =[]
    for n in range(num_of_gaps):

        gap_size = int(np.round(dist.rvs(shape1,shape2, loc=loc, scale=scale)))
        size_of_gaps.append(gap_size)
    return size_of_gaps

def sample_segment(dist_file):

    #open json file dist_file "offset_distributions" and call "num_offsets"
    with open(dist_file, "r") as f:
        dists = json.load(f)

    segment_size = dists["segment_size"]

    # get scipy distribution object from stored name
    dist = getattr(stats, segment_size["name"])

    shape = segment_size['arg'][0]
    loc = segment_size['loc']
    scale = segment_size['scale']
    segment_sample = int(np.round(dist.rvs(shape, loc=loc, scale=scale)))
    return segment_sample

def gap_locations(sizes_of_gaps, dist_file):

    num_of_gaps = len(sizes_of_gaps)

    START_MJD = 51544
    END_MJD =  60675

    current_time = START_MJD

    rows = []

    for i in range(num_of_gaps):

        segment_days = sample_segment(dist_file)

        current_time += segment_days

        gap_start = current_time

        if gap_start >= END_MJD:
            break

        gap_length = sizes_of_gaps[i]

        gap_end = min(
            gap_start + gap_length,
            END_MJD
        )

        rows.append({
            "Gap_Start": gap_start,
            "Gap_End": gap_end,
            "Gap_Length": gap_length
        })

        current_time = gap_end

    return pd.DataFrame(rows)