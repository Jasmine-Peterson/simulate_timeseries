#!/usr/bin/env python3

import sys
import numpy as np

if len(sys.argv) != 3:
    print("Usage:")
    print("    python3 create_simnoise_ctl_files.py <name> <harmonic> <sim_dir>")
    sys.exit()

name = sys.argv[1]
harmonic = sys.argv[2]
sim_dir= sys.argv[3]

YEAR = 365.25
# Sampling period given to Hector for each harmonic (see notes above).
HARMONIC_DT = {"annual": 1.0, "semiannual": 2.0}
OMEGA = {"annual": 2 * np.pi / YEAR, "semiannual": 4 * np.pi / YEAR}

#------------------------------------------------
def create_simulatenoise_ctl_file(name, harmonic):
#------------------------------------------------

    fp = open("simulatenoise.ctl","w")

    fp.write(f"SimulationDir              {sim_dir}/\n")
    fp.write(f"SimulationLabel         {name}\n")

    fp.write("NumberOfSimulations            1\n")
    fp.write("NumberOfPoints           9132\n")
    fp.write(f"SamplingPeriod          {HARMONIC_DT[harmonic]}\n")
    fp.write("NoiseModels           VaryingAnnual\n")
    fp.write("phi_fixed            0.9999\n")
    fp.write("TimeNoiseStart           0\n")
    fp.write("PhysicalUnit              mm\n")
    fp.write("RepeatableNoise          no\n")

    fp.close()

create_simulatenoise_ctl_file(name, harmonic)


print(f"Created simulatenoise control files for {name} ({harmonic})")