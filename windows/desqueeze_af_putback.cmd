@echo off
rem FX3 (7.02) / FX3A (2.02): Put back De-Squeeze AF & Tracking Box Fix (desqueeze_af_fx3_v1, d45).
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing: run setup.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -I -B "tools\camera_tests\CT6_memory_read_check\fx3_apply.py" desqueeze-af-putback %*
echo.
pause
