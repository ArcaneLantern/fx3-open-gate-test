#!/bin/bash
# FX3 (7.02) / FX3A (2.02): put higher bitrates (E20) back to stock.
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply hbr-putback "$@"
