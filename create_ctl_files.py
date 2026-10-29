#!/usr/bin/env python3

import sys

if len(sys.argv) != 3:
    print("Usage:")
    print("    python3 create_hector_ctls.py <station> <noise>")
    sys.exit()

station = sys.argv[1]
noise   = sys.argv[2].upper()


#------------------------------------------------
def create_removeoutliers_ctl_file(station):
#------------------------------------------------

    fp = open("removeoutliers.ctl","w")

    fp.write(f"DataFile              {station}.mom\n")
    fp.write("DataDirectory         ./obs_files\n")
    fp.write(f"OutputFile            ./pre_files/{station}.mom\n")

    fp.write("interpolate           no\n")

    fp.write("seasonalsignal        yes\n")
    fp.write("halfseasonalsignal    yes\n")

    fp.write("estimateoffsets       yes\n")
    fp.write("estimatepostseismic   yes\n")
    fp.write("estimateslowslipevent yes\n")

    fp.write("ScaleFactor           1.0\n")
    fp.write("PhysicalUnit          mm\n")

    fp.write("IQ_factor             3\n")

    fp.write("JSON                  yes\n")

    fp.close()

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

    ARP = 0
    MAQ = 0

    if noise == "AR1":
        ARP = 1
        MAQ = 0

    elif noise == "AR3":
        ARP = 3
        MAQ = 0

    elif noise == "AR5":
        ARP = 5
        MAQ = 0

    elif noise == "ARFI11":
        ARP = 1
        MAQ = 1

    noise_fullname = noise_lookup.get(noise)

    return noise_fullname, ARP, MAQ
noise_fullname, ARP, MAQ = noise_look_up(noise)
#------------------------------------------------
def create_estimatetrend_ctl_file(station,noise):
#------------------------------------------------

    fp = open("estimatetrend.ctl","w")

    fp.write(f"DataFile              {station}.mom\n")
    fp.write("DataDirectory         ./pre_files\n")
    fp.write(f"OutputFile            ./mom_files/{station}.mom\n")

    fp.write("interpolate           no\n")

    fp.write("PhysicalUnit          mm\n")
    fp.write("ScaleFactor           1.0\n")

    fp.write(
        f"NoiseModels           {noise_fullname}\n"
    )

    fp.write(f"AR_p                  {ARP}\n")
    fp.write(f"MA_q                  {MAQ}\n")
    fp.write("GGM_1mphi             6.9e-06\n")

    fp.write("seasonalsignal        yes\n")
    fp.write("halfseasonalsignal    yes\n")

    fp.write("estimateoffsets       yes\n")
    fp.write("estimatepostseismic   yes\n")
    fp.write("estimateslowslipevent yes\n")

    fp.write("JSON                  yes\n")

    fp.close()

#------------------------------------------------
def create_estimatespectrum_ctl_file(station):
#------------------------------------------------

    fp = open("estimatespectrum.ctl","w")

    fp.write(f"DataFile              {station}.mom\n")
    fp.write("DataDirectory         ./mom_files\n")

    fp.write("interpolate           no\n")

    fp.write("ScaleFactor           1.0\n")

    fp.write("WindowFunction        Parzen\n")

    fp.close()



#------------------------------------------------
def create_modelspectrum_ctl_file(noise):
#------------------------------------------------

    fp = open("modelspectrum.ctl","w")

    fp.write("PhysicalUnit          mm\n")
    fp.write("interpolate           no\n")

    fp.write(
        f"NoiseModels           {noise_fullname}\n"
    )
    fp.write(f"AR_p                  {ARP}\n")
    fp.write(f"MA_q                  {MAQ}\n")
    fp.write("GGM_1mphi             6.9e-06\n")

    fp.close()


create_removeoutliers_ctl_file(station)
create_estimatetrend_ctl_file(station,noise)
create_estimatespectrum_ctl_file(station)
create_modelspectrum_ctl_file(noise)

print(f"Created control files for {station} ({noise})")

