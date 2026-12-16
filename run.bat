@echo off
cd /d "%~dp0"
if not exist venv\Scripts\python.exe python -m venv venv
if not exist venv\Scripts\python.exe goto failed
venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto failed
if not exist .env copy .env.example .env
venv\Scripts\python.exe -m streamlit run app.py
pause
exit /b

:failed
echo.
echo Setup failed. Take a screenshot of this window.
pause
