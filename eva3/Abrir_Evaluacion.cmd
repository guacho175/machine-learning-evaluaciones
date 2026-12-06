@echo off
title Evaluacion 3 - Christian Galindez
cd /d "%~dp0"
py -3.12 "%~dp0software\iniciar.py"
if errorlevel 1 (
 echo Revisa el mensaje. Se necesita Python 3.12 de 64 bits y acceso a Internet en la primera apertura.
 pause
)
