@echo off
rem FX3 (7.02) / FX3A (2.02): Add 1.7x (code 5) & 1.8x (code 6) Anamorphic De-Squeeze Ratios (anamorphic_17_18x_fx3_v1).
rem OFFLINE-EMULATED ONLY -- NOT YET RUN ON PHYSICAL HARDWARE.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing: run setup.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -I -B "tools\camera_tests\CT6_memory_read_check\fx3_apply.py" anamorphic-17-18x %*
echo.
pause
