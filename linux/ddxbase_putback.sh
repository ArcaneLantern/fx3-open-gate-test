#!/bin/bash
# FX3 (7.02) / FX3A (2.02): put back the open-gate dead/hot-pixel fix (ddxbase_fx3_v1). Restores the commit word first (b17), then zeroes the cave (a17).
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply ddxbase-putback "$@"
