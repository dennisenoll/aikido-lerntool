@echo off
setlocal
cd /d %~dp0

set PYCMD=
if exist "%LOCALAPPDATA%\Python\bin\python.exe" set PYCMD="%LOCALAPPDATA%\Python\bin\python.exe"
if "%PYCMD%"=="" (
    for /f "delims=" %%P in ('where python 2^>nul') do (
        echo %%P | findstr /i "WindowsApps" >nul || if "%PYCMD%"=="" set PYCMD="%%P"
    )
)
if "%PYCMD%"=="" (
    for /f "delims=" %%P in ('where py 2^>nul') do (
        echo %%P | findstr /i "WindowsApps" >nul || if "%PYCMD%"=="" set PYCMD="%%P"
    )
)

if "%PYCMD%"=="" (
    echo Kein funktionierender Python gefunden. Siehe run.bat fuer Hinweise.
    pause
    exit /b 1
)

%PYCMD% -c "import flask" >nul 2>nul
if errorlevel 1 (
    echo Installiere Abhaengigkeiten...
    %PYCMD% -m pip install -r requirements.txt
    if errorlevel 1 ( pause & exit /b 1 )
)

%PYCMD% -m cli.main
set EXITCODE=%errorlevel%
echo.
echo CLI beendet ^(Exit-Code: %EXITCODE%^).
pause
exit /b %EXITCODE%
