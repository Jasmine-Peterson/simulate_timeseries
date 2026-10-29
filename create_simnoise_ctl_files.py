#!/usr/bin/env python3

import sys

if len(sys.argv) != 4:
    print("Usage:")
    print("    python3 create_simnoise_ctl_files.py <site> <noise> <sim_dir>")
    sys.exit()

site = sys.argv[1]
noise   = sys.argv[2].upper()
sim_dir= sys.argv[3]

#------------------------------------------------
def noise_look_up(noise):
    noise_lookup = {
        "PLWN"   : "Powerlaw White",
        "FNWN"   : "Flicker White",
        "GGMWN"  : "GGM White",
        "PL"     : "Powerlaw",
        "FN"     : "Flicker",
        "WN"     : "White",
        "RW"     : "RandomWalk",
        "GGM"    : "GGM",
        "FNGGM"  : "Flicker GGM",
        "RWGGM"  : "RandomWalk GGM",
        "AR1"    : "ARMA",
        "AR3"    : "ARMA",
        "AR5"    : "ARMA",
        "ARFI11" : "ARFIMA"
    }

    if noise == "AR1":
        ARP = 1
        MAQ  = 0

    elif noise == "AR3":
        ARP = 3
        MAQ  = 0

    elif noise == "AR5":
        ARP = 5
        MAQ  = 0

    elif noise == "ARFI11":
        ARP = 1
        MAQ  = 1
    else:
        ARP = "ARP"
        MAQ ="MAQ"
    noise_fullname = noise_lookup.get(noise)

    return noise_fullname, ARP, MAQ

noise_fullname, ARP, MAQ = noise_look_up(noise)

   
#------------------------------------------------
def create_simulatenoise_ctl_file(site, noise_fullname):
#------------------------------------------------

    fp = open("simulatenoise.ctl","w")

    fp.write(f"SimulationDir              {sim_dir}/\n")
    fp.write(f"SimulationLabel         {site}\n")

    fp.write("NumberOfSimulations            1\n")
    fp.write("NumberOfPoints           9132\n")
    fp.write("SamplingPeriod          1\n")
 
    fp.write(
        f"NoiseModels           {noise_fullname}\n"
    )

    fp.write(f"AR_p                  {ARP}\n")
    fp.write(f"MA_q                  {MAQ}\n")
    fp.write("GGM_1mphi             6.9e-06\n")

    fp.write("TimeNoiseStart           1000\n")
    fp.write("PhysicalUnit              mm\n")
    fp.write("RepeatableNoise          no\n")

    fp.close()

create_simulatenoise_ctl_file(site, noise_fullname)


print(f"Created simulatenoise control files for {site} ({noise})")