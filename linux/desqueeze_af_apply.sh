#!/bin/bash
# FX3 (7.02) / FX3A (2.02): De-Squeeze AF & Tracking Box Fix + HDMI r0==2 rect gate (desqueeze_af_fx3_v1).
# OFFLINE-EMULATED ONLY — NOT YET RUN ON PHYSICAL HARDWARE.
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply desqueeze-af "$@"
