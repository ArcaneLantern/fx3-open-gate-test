#!/bin/bash
# FX3 (7.02) / FX3A (2.02): disable temporal 3DNR (V16), spatial NR (Z16) and high-ISO LIM28 limiter in video.
# WRITES into the camera's memory (not firmware, not settings). A cold boot (battery out for 10 seconds) returns it to stock.
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply nr-off --nr-off --lim28-off "$@"
