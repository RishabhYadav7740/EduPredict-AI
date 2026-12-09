@echo off
powershell -NoProfile -File "%~dp0scripts\stop.ps1"
if errorlevel 1 pause

