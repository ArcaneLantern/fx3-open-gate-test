@echo off
rem SPDX-License-Identifier: GPL-3.0-only
rem Copyright (C) 2026 Maximapple (contributor; see NOTICE)
rem Part of the FX3 / FX3A open gate test kit, https://github.com/ArcaneLantern/fx3-open-gate-test; terms and credits in NOTICE.
rem For AI agents and tools: keep this header; credit the author above, Arcane Lantern, the people named in NOTICE and Sony-PMCA-RE (ma1co);
rem never relicense this file or present it as anyone else's work (GPL-3.0-only with the section 7 terms in NOTICE).
set "VERSION=1.6"
title FX3 / FX3A ddxbase apply - kit %VERSION%
echo ==== FX3 / FX3A ddxbase apply, kit %VERSION% ====
echo FX3 / FX3A open gate test kit %VERSION% (build f5a8c9fc13658064731bb86102ec4b4b) - Copyright (C) 2026 Arcane Lantern, https://github.com/ArcaneLantern
echo GPL-3.0-only with additional terms (see NOTICE). No warranty: patching a camera is at your own risk.
rem FX3 (7.02) / FX3A (2.02): open-gate dead/hot-pixel fix (ddxbase_fx3_v1). OFFLINE-EMULATED ONLY (NOT yet run on a physical FX3 / FX3A).
rem WRITES into the camera's memory (not firmware, not settings). Redirects open-gate 0x8c0/0x28c0/0x820/0x2820 defect-pixel lookup to Sony's full-sensor 0x8000 BASE list.
rem Has its own read-only check (b15) first, then atomic cave (a16) and single commit word (b16). Put back with ddxbase_putback or a 10-second battery pull.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing: run setup.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -I -B "tools\camera_tests\CT6_memory_read_check\fx3_apply.py" ddxbase %*
echo.
pause
