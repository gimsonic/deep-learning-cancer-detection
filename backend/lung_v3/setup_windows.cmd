@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.13 -m venv .venv
    if errorlevel 1 goto failed
)
.venv\Scripts\python.exe -m pip install -r runtime\requirements.txt
if errorlevel 1 goto failed
.venv\Scripts\python.exe -B runtime\verify_samples.py
if errorlevel 1 goto failed
echo Lung V3 setup and sample checks passed. Start your existing backend normally.
pause
exit /b 0
:failed
echo Lung V3 setup failed. See the error above. No other model environment was changed.
pause
exit /b 1
