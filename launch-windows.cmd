@echo off
cd /d "%~dp0"
py -3 -m ghost_signal %*
if errorlevel 1 pause
