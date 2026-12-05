#!/bin/bash
# FX3 (7.02) / FX3A (2.02): Clean 3:2 HDMI & uncropped 3:2 anamorphic HDMI de-squeeze (hdmi32_fx3_v1).
# OFFLINE-EMULATED ONLY — NOT YET RUN ON PHYSICAL HARDWARE.
# Volatile coprocessor RAM only (m43 read-only check, m44 apply); battery out for 10s returns stock.
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply hdmi32 "$@"
