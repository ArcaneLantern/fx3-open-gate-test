#!/bin/bash
# FX3 (7.02) / FX3A (2.02): Put back Clean 3:2 HDMI (hdmi32_fx3_v1, m45).
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply hdmi32-putback "$@"
