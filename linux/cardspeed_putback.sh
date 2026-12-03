#!/bin/bash
# FX3 (firmware 7.02): put the card-speed step (cardspeed_off_fx3_v1) back to stock (F20).
# WRITES into the camera's memory (not firmware, not settings). A cold boot (battery out for 10 seconds) also returns it to stock.
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply cardspeed-putback "$@"
