# YouTube Private Video Downloader

Script de Python para descargar videos privados de YouTube usando cookies de autenticación.

## 🌟 Características

- ✅ **Descarga de videos privados**: Accede a videos que requieren autenticación
- ✅ **Autenticación mediante cookies**: Usa tus cookies de YouTube para acceder a contenido restringido
- ✅ **Manejo robusto de errores**: Reintentos automáticos y gestión de errores específica
- ✅ **Interfaz intuitiva**: Línea de comandos fácil de usar con múltiples opciones
- ✅ **Barras de progreso en tiempo real**: Visualización detallada del progreso de descarga
- ✅ **Sistema de logging**: Registro detallado de todas las operaciones
- ✅ **Soporte para playlists**: Descarga playlists completas con un solo comando
- ✅ **Múltiples formatos**: Soporte para diferentes calidades de video
- ✅ **Confirmación opcional**: Puedes saltar confirmaciones para descargas automáticas

## 📋 Requisitos Previos

- **Python 3.8 o superior**
- **Conexión a internet**
- **Cookies válidas de YouTube** (en formato Netscape)

## 🚀 Instalación Rápida

### Opción 1: Instalación Automática (Windows)

1. **Ejecuta el script de configuración:**
   ```bash
   setup.bat
   ```

   Este script automáticamente:
   - Creará el entorno virtual de Python
   - Instalará todas las dependencias necesarias
   - Organizará tu archivo de cookies existente
   - Creará la estructura de directorios necesaria

2. **Activa el entorno virtual:**
   ```bash
   venv\Scripts\activate
   ```

### Opción 2: Instalación Manual

1. **Clona o crea el directorio del proyecto**

2. **Crea el entorno virtual:**
   ```bash
   python -m venv venv
   ```

3. **Activa el entorno virtual (Windows):**
   ```bash
   venv\Scripts\activate
   ```

   **En Linux/Mac:**
   ```bash
   source venv/bin/activate
   ```

4. **Instala las dependencias:**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. **Organiza tus cookies:**
   - Coloca tu archivo de cookies en `cookies/www.youtube.com.txt`

## 🍪 Obtención de Cookies

### Método Recomendado: Extensión del Navegador

1. **Instala la extensión "Get cookies.txt LOCALLY"** en tu navegador:
   - Chrome/Edge: [Get cookies.txt LOCALLY](https://chrome.google.com/webstore/detail/get-cookiestxt-locally/ccleplhajgmjoopinokdoknjmfjkboaf)
   - Firefox: [Get cookies.txt LOCALLY](https://addons.mozilla.org/en-US/firefox/addon/get-cookiestxt-locally/)

2. **Inicia sesión en YouTube** con la cuenta que tiene acceso al video privado

3. **Exporta las cookies:**
   - Haz clic en la extensión en tu navegador
   - Selecciona "Export" o "Descargar"
   - Guarda el archivo como `cookies/www.youtube.com.txt`

### Método Alternativo: Exportación Manual

1. **Abre las herramientas de desarrollador** en tu navegador (F12)

2. **Ve a la pestaña Application/Storage**

3. **Encuentra Cookies → https://www.youtube.com**

4. **Copia todas las cookies** en formato Netscape

## 📖 Uso del Script

### Uso Básico

```bash
python src/youtube_downloader.py "https://youtube.com/watch?v=VIDEO_ID"
```

### Con Archivo de Cookies Personalizado

```bash
python src/youtube_downloader.py "https://youtube.com/watch?v=VIDEO_ID" --cookies "mis_cookies.txt"
```

### Con Directorio de Salida Personalizado

```bash
python src/youtube_downloader.py "https://youtube.com/watch?v=VIDEO_ID" --output-dir "mis_videos"
```

### Sin Confirmación (Para Automatización)

```bash
python src/youtube_downloader.py "https://youtube.com/watch?v=VIDEO_ID" --no-confirmation
```

### Descargar Playlist Completa

```bash
python src/youtube_downloader.py "https://youtube.com/playlist?list=PLAYLIST_ID" --playlist
```

### Con Formato Específico

```bash
python src/youtube_downloader.py "https://youtube.com/watch?v=VIDEO_ID" --format "bestvideo+bestaudio"
```

## 🎯 Opciones de Línea de Comandos

| Opción | Descripción | Default |
|--------|-------------|---------|
| `url` | URL del video o playlist (requerido) | - |
| `--cookies` | Ruta al archivo de cookies | `cookies/www.youtube.com.txt` |
| `--output-dir` | Directorio de salida para videos | `downloads` |
| `--format` | Formato/calidad del video | `best` |
| `--no-confirmation` | Saltar confirmación antes de descargar | `False` |
| `--verbose` | Mostrar información detallada | `False` |
| `--playlist` | Descargar playlist completa | `False` |

## 📁 Estructura del Proyecto

```
descargar videos/
├── venv/                      # Entorno virtual de Python
├── src/
│   ├── __init__.py
│   ├── youtube_downloader.py  # Script principal
│   └── utils/
│       └── __init__.py
├── cookies/
│   └── www.youtube.com.txt     # Archivo de cookies
├── downloads/                  # Directorio para videos descargados
├── logs/                       # Directorio para logs
├── requirements.txt            # Dependencias del proyecto
├── setup.bat                   # Script de configuración
└── README.md                   # Esta documentación
```

## 🔧 Solución de Problemas

### Cookies Expiradas

**Síntoma:** Error de autenticación al intentar descargar videos privados

**Solución:**
1. Exporta las cookies nuevamente desde tu navegador
2. Reemplaza el archivo `cookies/www.youtube.com.txt`
3. Asegúrate de estar logueado en YouTube con la cuenta correcta

### Conexión Lenta

**Síntoma:** La descarga tarda mucho o se interrumpe

**Solución:**
- El script reintentará automáticamente hasta 3 veces
- Considera usar un formato más ligero: `--format "best"`
- Verifica tu conexión a internet

### Videos Muy Largos

**Síntoma:** Videos extensos tardan mucho en descargar

**Solución:**
- Usa `--format "best"` para optimizar la descarga
- Ten paciencia - los videos largos requieren más tiempo
- Verifica el progreso en la barra de progreso

### Error: "Archivo de cookies no encontrado"

**Síntoma:** El script no encuentra el archivo de cookies

**Solución:**
1. Verifica que el archivo exista en `cookies/www.youtube.com.txt`
2. O usa la opción `--cookies` para especificar la ruta
3. Ejecuta `setup.bat` para organizar las cookies automáticamente

### Error: "Formato de cookies incorrecto"

**Síntoma:** El archivo de cookies no tiene el formato esperado

**Solución:**
1. Asegúrate de usar el formato Netscape
2. Re-exporta las cookies usando la extensión recomendada
3. Verifica que el archivo comience con: `# Netscape HTTP Cookie File`

## 📊 Formatos de Video Soportados

- `best`: Mejor calidad disponible (default)
- `bestvideo+bestaudio`: Mejor video y audio separados
- `worst`: Peor calidad (para archivos pequeños)
- `mp4`: Formato MP4 específico
- Formatos personalizados de yt-dlp

## 🎓 Ejemplos Avanzados

### Descargar Múltiples Videos (Script Batch)

```batch
@echo off
venv\Scripts\activate
python src\youtube_downloader.py "https://youtube.com/watch?v=VIDEO1" --no-confirmation
python src\youtube_downloader.py "https://youtube.com/watch?v=VIDEO2" --no-confirmation
python src\youtube_downloader.py "https://youtube.com/watch?v=VIDEO3" --no-confirmation
```

### Integración con Otras Herramientas

```bash
# Descargar y luego procesar con ffmpeg
python src/youtube_downloader.py "URL" --no-confirmation && ffmpeg -i downloads/video.mp4 output.mp3
```

## 📝 Logging

El script genera archivos de log automáticamente en el directorio actual con el formato:
```
youtube_downloader_YYYYMMDD_HHMMSS.log
```

Estos logs contienen información detallada sobre:
- Proceso de descarga
- Errores y excepciones
- Velocidades de descarga
- Información del video

## ⚠️ Notas Importantes

1. **Privacidad**: Nunca compartas tu archivo de cookies públicamente, ya que contiene información de tu cuenta de YouTube

2. **Validez de Cookies**: Las cookies expiran después de un tiempo. Si obtienes errores de autenticación, re-exporta las cookies.

3. **Espacio en Disco**: Asegúrate de tener suficiente espacio para los videos que deseas descargar.

4. **Conexión Estable**: Una conexión estable es importante, especialmente para videos largos.

5. **Términos de Uso**: Solo descarga contenido para el que tienes permiso o que es de tu propiedad.

## 🛠️ Dependencias

- **yt-dlp**: Biblioteca principal para descarga de videos
- **colorama**: Colores en consola para mejor UX
- **requests**: Manejo de conexiones HTTP
- **tqdm**: Barras de progreso mejoradas
- **python-dotenv**: Manejo de variables de entorno

## 🤝 Contribuciones

Este proyecto es de código abierto. Si encuentras bugs o tienes sugerencias:
1. Reporta el issue con detalles del error
2. Incluye el archivo de log correspondiente
3. Proporciona ejemplos de cómo reproducir el problema

## 📄 Licencia

Este script se proporciona "tal cual" para uso personal y educativo. Respeta siempre los términos de servicio de YouTube y las leyes de derechos de autor aplicables.

## 🔗 Recursos Adicionales

- [yt-dlp Documentation](https://github.com/yt-dlp/yt-dlp)
- [YouTube API](https://developers.google.com/youtube/v3)
- [Get cookies.txt LOCALLY Extension](https://github.com/kairi003/Get-cookies.txt-LOCALLY)

---

**Nota:** Este script está diseñado para uso personal y educativo. Asegúrate de cumplir con los términos de servicio de YouTube y las leyes de derechos de autor de tu jurisdicción.