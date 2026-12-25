#!/bin/bash
# FX3 (7.02) / FX3A (2.02): apply HEVC All-Intra XAVC S-I 4K at 3840x2560 (Q19; offline-emulated only, NOT yet run on physical FX3 / FX3A hardware).
# Replaces AVC XAVC S-I (I19); stack after open_gate_apply_no_si.command or use fx3_apply.py apply --sihevc.
# WRITES into the camera's memory (not firmware, not settings). A cold boot (battery out for 10 seconds) returns it to stock.
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply sihevc "$@"
