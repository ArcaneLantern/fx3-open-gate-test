#!/bin/bash
# FX3 (7.02) / FX3A (2.02): open-gate dead/hot-pixel fix (ddxbase_fx3_v1). OFFLINE-EMULATED ONLY (NOT yet run on a physical FX3 / FX3A).
# WRITES into the camera's memory (not firmware, not settings). Redirects open-gate 0x8c0/0x28c0/0x820/0x2820 defect-pixel lookup to Sony's full-sensor 0x8000 BASE list.
# Has its own read-only check (b15) first, then atomic cave (a16) and single commit word (b16). Put back with ddxbase_putback or a 10-second battery pull.
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply ddxbase "$@"
