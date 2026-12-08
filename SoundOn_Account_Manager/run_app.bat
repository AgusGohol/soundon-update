@echo off
cd /d "%~dp0app"
where pyw >nul 2>nul
if %errorlevel%==0 (start "" pyw -3 soundon_dashboard.py & exit /b)
where pythonw >nul 2>nul
if %errorlevel%==0 (start "" pythonw soundon_dashboard.py & exit /b)
where py >nul 2>nul
if %errorlevel%==0 (py -3 soundon_dashboard.py) else (python soundon_dashboard.py)
if %errorlevel%==75 exit
pause
