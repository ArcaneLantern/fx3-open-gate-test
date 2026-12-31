#!/bin/bash
# FX3 (7.02) / FX3A (2.02): Put back De-Squeeze AF & Tracking Box Fix (desqueeze_af_fx3_v1, d45).
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply desqueeze-af-putback "$@"
