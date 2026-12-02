#!/bin/bash
# FX3 (7.02) / FX3A (2.02): put back only the playback step.
# WRITES into the camera's memory (not firmware, not settings). A cold boot (battery out for 10 seconds) returns it to stock; on the A7S III the power switch did too.
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply playback-putback "$@"
