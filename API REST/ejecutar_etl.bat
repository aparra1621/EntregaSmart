@echo off
cd /d "%~dp0"
"venv\Scripts\python.exe" "etl\proceso_etl.py" > "etl\etl_ejecucion.log" 2>&1
exit /b %errorlevel%