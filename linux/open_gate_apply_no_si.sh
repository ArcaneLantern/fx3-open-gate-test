#!/bin/bash
# FX3 (7.02) / FX3A (2.02): apply the default state without the XAVC S-I 4K step (XAVC HS 4K and XAVC S 4K only, as the first kit).
# WRITES into the camera's memory (not firmware, not settings). A cold boot (battery out for 10 seconds) returns it to stock; on the A7S III the power switch did too.
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply apply --no-si "$@"
