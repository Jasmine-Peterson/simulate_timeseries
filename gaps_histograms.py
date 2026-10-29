import pandas as pd
import pathlib as pl
import numpy as np
import matplotlib.pyplot as plt
import re
from datetime import datetime
from distfit import distfit
from scipy import stats
from paths import paths


gap_count_df = pd.read_csv(gap_sum_dir/"gap_counts.csv")
gap_df = pd.read_csv(gap_sum_dir/"gap_lengths.csv")
segment_df = pd.read_csv(gap_sum_dir/"segment_lengths.csv")


def num_of_gaps():
    shape = num_gaps_dist['arg'][0]
    loc = num_gaps_dist['loc']
    scale =num_gaps_dist['scale']
    num_of_gaps = int(np.round(pareto.rvs(shape, loc=loc, scale=scale)))
    return num_of_gaps

def size_of_gaps(num_of_gaps):
    shape1 = gaps_size_dist['arg'][0]
    shape2 = gaps_size_dist['arg'][1]
    loc = gaps_size_dist['loc']
    scale =gaps_size_dist['scale']

    size_of_gaps =[]
    for n in range(num_of_gaps):

        gap_size = int(np.round(beta.rvs(shape1,shape2, loc=loc, scale=scale)))
        size_of_gaps.append(gap_size)
    return size_of_gaps

def sample_segment():

    shape = seg_size_dist['arg'][0]
    loc = seg_size_dist['loc']
    scale = seg_size_dist['scale']
    segment_sample = int(np.round(pareto.rvs(shape, loc=loc, scale=scale)))
    return segment_sample

def gap_locations(sizes_of_gaps):

    num_of_gaps = len(sizes_of_gaps)

    START_MJD = 51544
    END_MJD = 58118

    current_time = START_MJD

    rows = []

    for i in range(num_of_gaps):

        segment_days = sample_segment()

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

