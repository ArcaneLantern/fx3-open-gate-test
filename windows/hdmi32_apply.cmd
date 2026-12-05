@echo off
rem FX3 (7.02) / FX3A (2.02): Clean 3:2 HDMI & uncropped 3:2 anamorphic HDMI de-squeeze (hdmi32_fx3_v1).
rem OFFLINE-EMULATED ONLY -- NOT YET RUN ON PHYSICAL HARDWARE.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing: run setup.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -I -B "tools\camera_tests\CT6_memory_read_check\fx3_apply.py" hdmi32 %*
echo.
pause
