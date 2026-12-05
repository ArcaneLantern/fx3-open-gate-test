#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
python3 windows/tools/camera_tests/CT6_memory_read_check/fx3_apply.py brightmag-putback "$@"
read -n 1 -s -r -p "Press any key to close..."
