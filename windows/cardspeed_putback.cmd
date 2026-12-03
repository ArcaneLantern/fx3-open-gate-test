@echo off
rem FX3 (firmware 7.02): put the card-speed step (cardspeed_off_fx3_v1) back to stock (F20).
rem WRITES into the camera's memory (not firmware, not settings). A cold boot (battery out for 10 seconds) also returns it to stock.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing: run setup.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -I -B "tools\camera_tests\CT6_memory_read_check\fx3_apply.py" cardspeed-putback %*
echo.
pause
