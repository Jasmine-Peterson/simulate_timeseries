# run_simulatenoise.py

import io
import sys
import hector.simulatenoise as sn

sys.stdin = io.StringIO("1\n")

sys.argv = [
    "simulatenoise",
    "-i",
    sys.argv[1]
]

sn.main()