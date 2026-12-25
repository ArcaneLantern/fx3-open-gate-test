@echo off
rem FX3 (7.02) / FX3A (2.02): put HEVC All-Intra XAVC S-I 4K (Q20) back to stock.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing: run setup.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -I -B "tools\camera_tests\CT6_memory_read_check\fx3_apply.py" sihevc-putback %*
echo.
pause
