@echo off
chcp 65001 >nul
setlocal
set "EU=%~f0"
title Instalar o EasyCad para SolidWorks
set "ORIGEM=%~dp0"
set "DESTINO=%ProgramFiles%\EasyCad"
set "REGASM=%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\RegAsm.exe"
set "ID={7D0B7C5E-3B1F-4E57-9C0A-26914EA5CAD1}"

if not exist "%ORIGEM%EasyCad.dll" goto semdll
if not exist "%REGASM%" goto semnet
tasklist /FI "IMAGENAME eq SLDWORKS.exe" 2>nul | find /I "SLDWORKS.exe" >nul
if not errorlevel 1 goto aberto

rem Liga o EasyCad para esta conta do Windows; o resto precisa de administrador.
reg add "HKCU\Software\SolidWorks\AddInsStartup\%ID%" /ve /t REG_DWORD /d 1 /f >nul
net session >nul 2>&1
if not errorlevel 1 goto admin
echo O Windows vai pedir permissao de administrador.
powershell -NoProfile -Command "try { Start-Process -FilePath $env:EU -Verb RunAs } catch { exit 1 }"
if errorlevel 1 goto semadmin
exit /b 0

:admin
if not exist "%DESTINO%\icones" mkdir "%DESTINO%\icones"
copy /y "%ORIGEM%EasyCad.dll" "%DESTINO%\" >nul || goto falhou
copy /y "%ORIGEM%icones\*.png" "%DESTINO%\icones\" >nul || goto falhou
xcopy /y /e /i "%ORIGEM%licencas" "%DESTINO%\licencas" >nul
rem Tira a marca de arquivo baixado da internet, que impede o carregamento.
powershell -NoProfile -Command "Get-ChildItem -LiteralPath $env:DESTINO -Recurse | Unblock-File"
"%REGASM%" "%DESTINO%\EasyCad.dll" /codebase /nologo >"%TEMP%\easycad-instalar.log" 2>&1
if errorlevel 1 goto falhou
echo.
echo EasyCad instalado. Abra o SolidWorks e uma peca nova: a aba EasyCad aparece no alto.
echo Se nao aparecer, marque EasyCad em Ferramentas ^> Suplementos.
echo.
pause
exit /b 0

:semdll
echo Nao achei o EasyCad.dll ao lado deste arquivo.
echo Extraia o ZIP inteiro para uma pasta e rode o instalar.bat de la.
goto fim
:semnet
echo Falta o .NET Framework 4.8 de 64 bits. Ele vem no Windows 10 e no 11; atualize o Windows.
goto fim
:aberto
echo Feche o SolidWorks e rode de novo.
goto fim
:semadmin
echo Sem a permissao de administrador nao da para instalar. Nada foi copiado.
goto fim
:falhou
echo A instalacao falhou.
if exist "%TEMP%\easycad-instalar.log" type "%TEMP%\easycad-instalar.log"
:fim
echo.
pause
exit /b 1
