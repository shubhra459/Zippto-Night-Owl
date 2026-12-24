@echo off
setlocal
cd /d "%~dp0"
if not exist "app.py" goto error
if not exist ".venv\Scripts\python.exe" (
    echo Creating a local Python environment...
    python -m venv .venv
    if errorlevel 1 goto error
)
".venv\Scripts\python.exe" -c "import streamlit, pandas, altair, scipy" 2>nul
if errorlevel 1 (
    echo Installing dependencies from requirements.txt ...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto error
)
".venv\Scripts\python.exe" -m streamlit run app.py
if errorlevel 1 goto error
exit /b 0
:error
echo Check that the ZIP is fully extracted and Python is installed. See error above.
pause
exit /b 1
