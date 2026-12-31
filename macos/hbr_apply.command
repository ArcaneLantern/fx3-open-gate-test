#!/bin/bash
# FX3 (7.02) / FX3A (2.02): apply higher bitrates (200/300 Mbps for 40 4K Long-GOP profiles, E19; offline-emulated only, NOT yet run on physical FX3 / FX3A hardware).
# Works standalone or with 3840x2560 open gate (L19). Use a fast card (V60/V90 or CFexpress).
# WRITES into the camera's memory (not firmware, not settings). A cold boot (battery out for 10 seconds) returns it to stock.
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply hbr "$@"
