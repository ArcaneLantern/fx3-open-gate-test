#!/bin/bash
# FX3 (7.02) / FX3A (2.02): HDMI Cinema OSD / VDF & chunk 0x17 3:2 OSD rect preservation (hdmi32_pro_fx3_v1).
# OFFLINE-EMULATED ONLY — NOT YET RUN ON PHYSICAL HARDWARE.
# Volatile coprocessor RAM only (m46 read-only check, m47 apply); battery out for 10s returns stock.
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply hdmi32-pro "$@"
