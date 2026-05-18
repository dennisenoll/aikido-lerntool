@echo off
REM Diagnose-Skript: zeigt, welches Python gefunden wird und ob Flask installiert ist.
setlocal
cd /d %~dp0

echo ===========================================================
echo Diagnose Aikido-Lerntool
echo ===========================================================
echo.

echo [1] py-Launcher:
where py 2>nul
py --version 2>nul
echo.

echo [2] python im PATH:
where python 2>nul
python --version 2>nul
echo.

echo [3] Expliziter Pfad %%LOCALAPPDATA%%\Python\bin\python.exe:
if exist "%LOCALAPPDATA%\Python\bin\python.exe" (
    echo    vorhanden
    "%LOCALAPPDATA%\Python\bin\python.exe" --version
) else (
    echo    nicht vorhanden
)
echo.

echo [4] Welche Interpreter kennt py?
py --list 2>nul
echo.

echo [5] Flask installiert ^(py^)?
py -c "import flask; print('Flask', flask.__version__)" 2>&1
echo.

echo [6] Aktueller Ordner:
cd
echo.

echo ===========================================================
echo Fertig.
pause
