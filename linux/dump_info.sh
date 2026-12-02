#!/bin/bash
# FX3 (7.02) / FX3A (2.02): read-only dump of facts for the port (logs, tables, memory map).
# READ-ONLY: nothing in the camera's memory or settings is changed. Extra options are passed on, e.g.  --dry-run  --selftest
cd "$(dirname "$0")" || exit 1
case " $* " in
  *" --dry-run "*|*" --selftest "*) exec "$PWD/run.sh" run dump "$@" ;;
esac
read -r -p "Firmware version shown in the camera's menu (Setup, Version), 7.02 for FX3 or 2.02 for FX3A: " FWV
echo "The results go to windows/camera_private (newest folder). Zip that folder and send it back."
exec "$PWD/run.sh" run dump --go --firmware-shown "$FWV" "$@"
