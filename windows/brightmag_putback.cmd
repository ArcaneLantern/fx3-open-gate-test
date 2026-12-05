@echo off
cd /d "%~dp0\.."
py -3 windows\tools\camera_tests\CT6_memory_read_check\fx3_apply.py brightmag-putback %*
pause
