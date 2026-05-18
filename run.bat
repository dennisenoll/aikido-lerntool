@echo off
setlocal
cd /d %~dp0

REM Echten Python finden — WindowsApps-Stubs ausschliessen.
set PYCMD=

REM 1. Priorität: die explizite python.org-Installation unter %LOCALAPPDATA%\Python\bin\
if exist "%LOCALAPPDATA%\Python\bin\python.exe" set PYCMD="%LOCALAPPDATA%\Python\bin\python.exe"

REM 2. Priorität: alle anderen python.exe/py.exe im PATH, aber NICHT aus WindowsApps.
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
    echo.
    echo Kein funktionierender Python-Interpreter gefunden.
    echo Abhilfe:
    echo   A^) Python installieren: https://www.python.org/downloads/
    echo      Bei der Installation Haken setzen bei "Add python.exe to PATH".
    echo   B^) Microsoft-Store-Umleitung deaktivieren:
    echo      Einstellungen -^> Apps -^> Erweiterte App-Einstellungen
    echo      -^> App-Ausfuehrungsaliase -^> python.exe und python3.exe AUS.
    echo.
    pause
    exit /b 1
)

echo Verwende Python: %PYCMD%
echo.

REM Flask sicherstellen
%PYCMD% -c "import flask" >nul 2>nul
if errorlevel 1 (
    echo Flask nicht installiert. Installiere jetzt ^(einmalig^)...
    %PYCMD% -m pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo Installation fehlgeschlagen. Siehe Meldungen oben.
        pause
        exit /b 1
    )
)

echo ===========================================================
echo  Aikido-Lerntool laeuft auf http://127.0.0.1:5055
echo  Im Browser oeffnen. Beenden mit Strg-C in diesem Fenster.
echo ===========================================================
echo.

%PYCMD% -m app
set EXITCODE=%errorlevel%

echo.
echo ===========================================================
echo App beendet ^(Exit-Code: %EXITCODE%^).
echo ===========================================================
pause
exit /b %EXITCODE%
