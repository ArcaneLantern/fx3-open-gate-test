#!/bin/bash
# FX3 (7.02) / FX3A (2.02): Put back HDMI Cinema OSD 3:2 (hdmi32_pro_fx3_v1, m48).
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply hdmi32-pro-putback "$@"
