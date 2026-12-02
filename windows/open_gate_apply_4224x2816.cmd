@echo off
rem FX3 (7.02) / FX3A (2.02): apply the 4224x2816 state (NOT RUN ON A CAMERA YET): the central 4224x2816 of the sensor pixel for pixel in XAVC HS 4K and XAVC S 4K at 24p and at 30p (NTSC) / 25p (PAL), and the screen step. No XAVC S-I in this state.
rem WRITES into the camera's memory (not firmware, not settings). A cold boot (battery out for 10 seconds) returns it to stock; on the A7S III the power switch did too.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing: run setup.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -I -B "tools\camera_tests\CT6_memory_read_check\fx3_apply.py" apply4224 %*
echo.
pause
