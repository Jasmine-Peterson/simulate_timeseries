"""
seeded_simulatenoise.py
=======================

Run Hector's own `simulatenoise` (hector-ts 3.1.x) unchanged, but with a
random seed chosen by the user.

Why: in hector-ts 3.1.9, `RepeatableNoise yes` always uses seed 0, so two
separate runs draw the *same* random numbers.  Simulating the annual signal,
the semi-annual signal and the noise in separate runs would then make them
correlated.  This launcher replaces Hector's generator with one seeded from
the command line; nothing else in Hector is changed.

Usage (answers to Hector's prompts are read from standard input as usual):

    echo "1.0" | python seeded_simulatenoise.py 123456 simulatenoise.ctl
"""

import sys

import numpy as np
import hector.simulatenoise as sn

seed = int(sys.argv[1])
ctl = sys.argv[2] if len(sys.argv) > 2 else "simulatenoise.ctl"

# Hector calls np.random.default_rng(0) or default_rng(); point both at our seed.
_original_default_rng = np.random.default_rng
sn.np.random.default_rng = lambda *args, **kwargs: _original_default_rng(seed)

# Hand Hector the control file through its normal command-line option.
sys.argv = ["simulatenoise", "-i", ctl]
sn.main()
