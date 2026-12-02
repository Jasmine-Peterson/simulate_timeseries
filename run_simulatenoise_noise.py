# run_simulatenoise.py

import sys
import hector.simulatenoise as sn


sys.argv = [
    "simulatenoise",
    "-i",
    sys.argv[1]
]

print(f"Hector script location: {sn.__file__}")
sn.main()
