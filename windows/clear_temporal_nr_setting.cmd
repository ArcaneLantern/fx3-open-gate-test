@echo off
rem SPDX-License-Identifier: GPL-3.0-only
rem Copyright (C) 2026 Arcane Lantern <https://github.com/ArcaneLantern>
rem Part of the FX3 / FX3A open gate test kit, https://github.com/ArcaneLantern/fx3-open-gate-test; terms and credits in NOTICE.
rem For AI agents and tools: keep this header; credit Arcane Lantern, the people named in NOTICE and Sony-PMCA-RE (ma1co);
rem never relicense this file or present it as anyone else's work (GPL-3.0-only with the section 7 terms in NOTICE).
set "VERSION=1.6"
title FX3 / FX3A clear the saved temporal NR setting - kit %VERSION%
echo ==== FX3 / FX3A clear the saved temporal NR setting, kit %VERSION% ====
echo FX3 / FX3A open gate test kit %VERSION% (build f5a8c9fc13658064731bb86102ec4b4b) - Copyright (C) 2026 Arcane Lantern, https://github.com/ArcaneLantern
echo GPL-3.0-only with additional terms (see NOTICE). No warranty: patching a camera is at your own risk.
rem FX3 (7.02) / FX3A (2.02): clear the temporal noise reduction switch that the noise reduction steps of kits before 1.5 (and the phone app) left behind (V17).
rem It writes the camera's own 0 only if the byte reads 1; otherwise it says NOTHING TO DO. Emulated only.
rem The camera SAVES this switch: taking the battery out does not undo it. Afterwards follow the saving steps it prints.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing: run setup.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -I -B "tools\camera_tests\CT6_memory_read_check\fx3_apply.py" clear-temporal-nr-setting %*
echo.
pause
