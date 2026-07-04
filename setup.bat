@echo off
echo ========================================
echo YouTube Private Video Downloader
echo Script de Configuracion Inicial
echo ========================================
echo.

REM Verificar que Python este instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python no esta instalado o no esta en el PATH
    echo Por favor, instala Python 3.8 o superior
    echo https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python detectado
echo.

REM Crear directorio venv si no existe
if not exist "venv" (
    echo [1/5] Creando entorno virtual...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Error al crear entorno virtual
        pause
        exit /b 1
    )
    echo [OK] Entorno virtual creado
) else (
    echo [1/5] Entorno virtual ya existe
)
echo.

REM Activar entorno virtual e instalar dependencias
echo [2/5] Activando entorno virtual...
call venv\Scripts\activate
if errorlevel 1 (
    echo [ERROR] Error al activar entorno virtual
    pause
    exit /b 1
)
echo [OK] Entorno virtual activado
echo.

REM Actualizar pip
echo [3/5] Actualizando pip...
python -m pip install --upgrade pip --quiet
if errorlevel 1 (
    echo [WARNING] Error al actualizar pip (continuando...)
) else (
    echo [OK] Pip actualizado
)
echo.

REM Instalar dependencias
echo [4/5] Instalando dependencias...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERROR] Error al instalar dependencias
    pause
    exit /b 1
)
echo [OK] Dependencias instaladas
echo.

REM Crear directorios necesarios
echo [5/5] Creando directorios necesarios...
if not exist "cookies" mkdir cookies
if not exist "downloads" mkdir downloads
if not exist "logs" mkdir logs
echo [OK] Directorios creados
echo.

REM Organizar cookies si existe el archivo original
if exist "www.youtube.com_cookies (1).txt" (
    echo [INFO] Organizando archivo de cookies...
    copy "www.youtube.com_cookies (1).txt" "cookies\www.youtube.com.txt" >nul
    echo [OK] Cookies organizadas en cookies\www.youtube.com.txt
    echo.
)

REM Crear archivos __init__.py necesarios
echo [INFO] Creando archivos de inicializacion...
if not exist "src\__init__.py" echo. > src\__init__.py
if not exist "src\utils\__init__.py" echo. > src\utils\__init__.py
echo [OK] Archivos de inicializacion creados
echo.

REM Mostrar resumen
echo ========================================
echo CONFIGURACION COMPLETADA EXITOSAMENTE
echo ========================================
echo.
echo Para usar el script:
echo.
echo 1. Activar el entorno virtual:
echo    venv\Scripts\activate
echo.
echo 2. Ejecutar el script:
echo    python src\youtube_downloader.py "URL_DEL_VIDEO"
echo.
echo Ejemplos de uso:
echo   python src\youtube_downloader.py "https://youtube.com/watch?v=VIDEO_ID"
echo   python src\youtube_downloader.py "https://youtube.com/watch?v=VIDEO_ID" --no-confirmation
echo   python src\youtube_downloader.py "https://youtube.com/playlist?list=PLAYLIST_ID" --playlist
echo.
echo Archivo de cookies: cookies\www.youtube.com.txt
echo Directorio de descargas: downloads\
echo.
echo ========================================
pause