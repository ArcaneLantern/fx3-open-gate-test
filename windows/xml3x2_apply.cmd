@echo off
rem FX3 (7.02) / FX3A (2.02): scoped 3:2 NRT XML sidecar + Long-GOP AVC level fix (xml3x2_fx3_v1).
rem OFFLINE-EMULATED ONLY (NOT yet run on a physical FX3 / FX3A; identical mechanism hardware-proven on ZV-E1 2.02).
rem WRITES into the camera's memory (not firmware, not settings). Fixes M01.XML VideoLayout and Long-GOP AVC level for open-gate clips only; stock 1080p/720p/16:9 untouched.
rem Has its own read-only check (x36) first, then writes cave + AVC level + hook LAST (x37). Put back with xml3x2_putback or a 10-second battery pull.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing: run setup.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -I -B "tools\camera_tests\CT6_memory_read_check\fx3_apply.py" xml3x2 %*
echo.
pause
