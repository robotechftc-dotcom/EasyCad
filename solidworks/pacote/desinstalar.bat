@echo off
chcp 65001 >nul
setlocal
set "EU=%~f0"
title Remover o EasyCad para SolidWorks
set "DESTINO=%ProgramFiles%\EasyCad"
set "REGASM=%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\RegAsm.exe"
set "ID={7D0B7C5E-3B1F-4E57-9C0A-26914EA5CAD1}"

tasklist /FI "IMAGENAME eq SLDWORKS.exe" 2>nul | find /I "SLDWORKS.exe" >nul
if not errorlevel 1 goto aberto
reg delete "HKCU\Software\SolidWorks\AddInsStartup\%ID%" /f >nul 2>&1
net session >nul 2>&1
if not errorlevel 1 goto admin
echo O Windows vai pedir permissao de administrador.
powershell -NoProfile -Command "try { Start-Process -FilePath $env:EU -Verb RunAs } catch { exit 1 }"
exit /b 0

:admin
if exist "%DESTINO%\EasyCad.dll" "%REGASM%" "%DESTINO%\EasyCad.dll" /unregister /nologo >nul 2>&1
del /q "%DESTINO%\EasyCad.dll" "%DESTINO%\icones\*.png" 2>nul
rmdir /s /q "%DESTINO%\licencas" 2>nul
rmdir "%DESTINO%\icones" 2>nul
rmdir "%DESTINO%" 2>nul
echo EasyCad removido. As pecas que voce criou continuam iguais.
pause
exit /b 0

:aberto
echo Feche o SolidWorks e rode de novo.
pause
exit /b 1
