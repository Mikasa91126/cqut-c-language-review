@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
if exist "%~dp0runtime\python.exe" (
  start "C Review Service" cmd /k "%~dp0runtime\python.exe" "%~dp0code_runner.py"
) else (
  start "C Review Service" cmd /k python "%~dp0code_runner.py"
)
timeout /t 2 /nobreak >nul
start "" http://127.0.0.1:8766/
