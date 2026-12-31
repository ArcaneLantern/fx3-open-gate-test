@echo off
rem FX3 (7.02) / FX3A (2.02): apply HEVC All-Intra XAVC S-I 4K at 3840x2560 (Q19; offline-emulated only, NOT yet run on physical FX3 / FX3A hardware).
rem Replaces AVC XAVC S-I (I19); stack after open_gate_apply_no_si.cmd or use fx3_apply.py apply --sihevc.
rem WRITES into the camera's memory (not firmware, not settings). A cold boot (battery out for 10 seconds) returns it to stock.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing: run setup.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -I -B "tools\camera_tests\CT6_memory_read_check\fx3_apply.py" sihevc %*
echo.
pause
