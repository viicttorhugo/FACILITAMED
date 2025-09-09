@echo off
setlocal ENABLEDELAYEDEXPANSION

echo ==============================================
echo   COMPILANDO FACILITAMED (com icone)
echo ==============================================

REM Caminhos absolutos com base na pasta deste BAT
set ROOT=%~dp0
set ICON=%ROOT%assets\facilitamed.ico

REM Verifica se o ICO existe
if not exist "%ICON%" (
  echo [ERRO] Nao encontrei o arquivo de icone:
  echo        "%ICON%"
  echo        Crie/coloque "facilitamed.ico" em .\assets\ e tente novamente.
  pause
  exit /b 1
)

REM Limpa build anterior
rmdir /s /q "%ROOT%build" 2>nul
rmdir /s /q "%ROOT%dist"  2>nul
del /q "%ROOT%FacilitaMed.spec" 2>nul

REM Garante pacotes basicos
pip install --upgrade pyinstaller reportlab pillow openai

REM Compila (onefile, sem console), com icone e recursos
pyinstaller --clean --onefile --noconsole ^
  --icon "%ICON%" ^
  --name "FacilitaMed" ^
  --add-data "%ROOT%assets;assets" ^
  --add-data "%ROOT%data;data" ^
  "%ROOT%main.py"

echo ==============================================
echo   COMPILACAO FINALIZADA!
echo   Arquivo: "%ROOT%dist\FacilitaMed.exe"
echo ==============================================
pause
