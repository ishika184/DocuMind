@echo off
cd /d "%~dp0"
if not exist pyproject.toml (echo Please extract the whole zip first. & pause & exit /b 1)
set PY=python
where py >nul 2>nul && set PY=py -3
%PY% -c "import sys; sys.exit(sys.version_info < (3,10))" || (echo Install Python 3.12 from python.org and tick "Add to PATH". & pause & exit /b 1)
if not exist .venv\Scripts\python.exe %PY% -m venv .venv || goto fail
.venv\Scripts\python.exe -m pip install -e . || goto fail
.venv\Scripts\python.exe -m documind.cli || goto fail
start "" http://localhost:8000
.venv\Scripts\python.exe -m documind.web || goto fail
pause
exit /b 0
:fail
echo Something failed. Copy the error text above.
pause
exit /b 1
