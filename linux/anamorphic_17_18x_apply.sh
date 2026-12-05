#!/bin/bash
# FX3 (7.02) / FX3A (2.02): Add 1.7x (code 5) & 1.8x (code 6) Anamorphic De-Squeeze Ratios (anamorphic_17_18x_fx3_v1).
# OFFLINE-EMULATED ONLY — NOT YET RUN ON PHYSICAL HARDWARE.
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply anamorphic-17-18x "$@"
