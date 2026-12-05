#!/bin/bash
# FX3 (7.02) / FX3A (2.02): Put back 1.7x / 1.8x Anamorphic De-Squeeze Ratios (anamorphic_17_18x_fx3_v1, d48).
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply anamorphic-17-18x-putback "$@"
