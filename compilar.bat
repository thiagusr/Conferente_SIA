@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title Compilando Conferente SIA

rem ================================================================
rem  Compila o Conferente SIA em UM UNICO executavel (PyInstaller).
rem  Nao precisa de administrador, nem para compilar nem para usar.
rem  Quem usar o .exe NAO precisa ter Python instalado.
rem
rem  Estrutura esperada nesta pasta:
rem     conferente_sia.py
rem     compilar.bat
rem     img\icone.ico  img\icone_64.png
rem     img\logo_carregamento.png  img\logo_sobre.png  img\logo_topo.png
rem     dependencias\   (opcional: PyInstaller para compilar sem internet)
rem  Resultado: Compilado\Conferente SIA.exe
rem ================================================================

set "NOME=Conferente SIA"
set "SCRIPT=conferente_sia.py"
set "IMG=%~dp0img"
set "DEP=%~dp0dependencias"
set "SAIDA=%~dp0Compilado"
set "TEMP_BUILD=%~dp0_build_tmp"

rem --- Python (so na maquina que compila) --------------------------
set "PY="
where py >nul 2>&1 && set "PY=py -3"
if not defined PY (
    where python >nul 2>&1 && set "PY=python"
)
if not defined PY (
    echo [ERRO] Python nao encontrado nesta maquina.
    if exist "%DEP%\python-*.exe" (
        echo        Instale o Python pelo instalador da pasta "dependencias":
        for %%P in ("%DEP%\python-*.exe") do echo           %%~nxP
    ) else (
        echo        Baixe o Python 3 em python.org.
    )
    echo        No instalador: marque "Add python.exe to PATH", desmarque
    echo        "Use admin privileges when installing py.exe" e use "Install Now".
    pause
    exit /b 1
)

rem --- Arquivos obrigatorios ---------------------------------------
for %%F in ("%SCRIPT%" "img\icone.ico" "img\icone_64.png" "img\logo_carregamento.png" "img\logo_sobre.png" "img\logo_topo.png") do (
    if not exist "%%~F" (
        echo [ERRO] Arquivo nao encontrado: %%~F
        pause
        exit /b 1
    )
)

rem --- PyInstaller -------------------------------------------------
rem  1o) versao guardada na pasta "dependencias" (sem internet)
rem  2o) se nao houver a pasta ou falhar, versao mais recente pela internet
rem  Em cada tentativa, se faltar permissao, instala so para o usuario.
echo.
echo [1/2] Instalando o PyInstaller...
set "INSTALADO="
if exist "%DEP%\requirements.txt" (
    echo        Usando a pasta "dependencias" ^(sem internet^)...
    call :pip --no-index --find-links "%DEP%" -r "%DEP%\requirements.txt"
)
if not defined INSTALADO (
    echo        Baixando pela internet...
    call :pip --upgrade pyinstaller
)
if not defined INSTALADO (
    echo [ERRO] Falha ao instalar o PyInstaller.
    pause
    exit /b 1
)

rem --- Limpeza da compilacao anterior ------------------------------
if exist "%SAIDA%\%NOME%.exe" del /f /q "%SAIDA%\%NOME%.exe"
if exist "%SAIDA%\%NOME%.exe" (
    echo [ERRO] Nao foi possivel apagar "%SAIDA%\%NOME%.exe". Feche o programa e tente de novo.
    pause
    exit /b 1
)
if exist "%TEMP_BUILD%" rmdir /s /q "%TEMP_BUILD%"

rem --- Compilacao --------------------------------------------------
rem  --onefile : um unico .exe com tudo dentro (Python, Tk, imagens)
rem  --noupx   : sem compressao UPX (descompactar atrasaria a abertura)
rem  -OO       : bytecode otimizado
rem  Somente as imagens usadas pelo programa vao para dentro do .exe
rem  (os arquivos .xcf e .svg ficam de fora).
echo.
echo [2/2] Compilando...
%PY% -OO -m PyInstaller --noconfirm --clean --onefile --windowed --noupx ^
    --name "%NOME%" ^
    --icon "%IMG%\icone.ico" ^
    --add-data "%IMG%\icone.ico;img" ^
    --add-data "%IMG%\icone_64.png;img" ^
    --add-data "%IMG%\logo_carregamento.png;img" ^
    --add-data "%IMG%\logo_sobre.png;img" ^
    --add-data "%IMG%\logo_topo.png;img" ^
    --distpath "%SAIDA%" ^
    --workpath "%TEMP_BUILD%" ^
    --specpath "%TEMP_BUILD%" ^
    --exclude-module unittest --exclude-module pydoc --exclude-module doctest ^
    --exclude-module pdb --exclude-module lib2to3 --exclude-module test ^
    "%SCRIPT%"
if errorlevel 1 (
    echo [ERRO] A compilacao falhou. Veja as mensagens acima.
    pause
    exit /b 1
)

if exist "%TEMP_BUILD%" rmdir /s /q "%TEMP_BUILD%"

echo.
echo ================================================================
echo  Pronto: "%SAIDA%\%NOME%.exe"
echo  Basta distribuir esse unico arquivo.
echo  Opcional: uma pasta "img" ao lado do .exe substitui as imagens
echo  embutidas, sem precisar recompilar.
echo ================================================================
pause
endlocal
exit /b 0

:pip
%PY% -m pip install --quiet --disable-pip-version-check %*
if not errorlevel 1 (
    set "INSTALADO=1"
    exit /b 0
)
%PY% -m pip install --user --quiet --disable-pip-version-check %*
if not errorlevel 1 set "INSTALADO=1"
exit /b 0
