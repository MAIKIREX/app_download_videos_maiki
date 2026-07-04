#!/usr/bin/env python3
"""
YouTube Private Video Downloader
Script para descargar videos privados de YouTube usando cookies de autenticación
"""

import yt_dlp
import os
import sys
import argparse
import logging
from pathlib import Path
from colorama import init, Fore, Style
from datetime import datetime


# Custom exceptions
class YouTubeDownloaderError(Exception):
    """Base class for YouTube downloader errors"""
    pass


class CookieValidationError(YouTubeDownloaderError):
    """Error when cookies file is invalid or expired"""
    pass


class PrivateVideoAccessError(YouTubeDownloaderError):
    """Error when cannot access private video with current cookies"""
    pass


class NetworkError(YouTubeDownloaderError):
    """Network-related errors"""
    pass


class YouTubeDownloader:
    """Clase principal para descargar videos privados de YouTube usando cookies"""

    def __init__(self, cookies_file, output_dir='downloads', verbose=False):
        """
        Inicializa el downloader con archivo de cookies y directorio de salida

        Args:
            cookies_file (str): Ruta al archivo de cookies en formato Netscape
            output_dir (str): Directorio donde se guardarán los videos descargados
            verbose (bool): Mostrar la salida detallada (debug) de yt-dlp
        """
        self.cookies_file = cookies_file
        self.output_dir = Path(output_dir)
        self.verbose = verbose
        self.logger = None

        # Inicializar colorama para colores en consola
        init(autoreset=True)

        # Configurar logging y directorios
        self.setup_logging()
        self.setup_directories()

        # Validar cookies
        try:
            self.validate_cookies()
            print(f"{Fore.GREEN}[OK] Cookies validas encontradas{Style.RESET_ALL}")
        except CookieValidationError as e:
            print(f"{Fore.RED}[ERROR] Error con las cookies: {e}{Style.RESET_ALL}")
            sys.exit(1)

    def setup_logging(self):
        """Configura el sistema de logging"""
        log_filename = f'youtube_downloader_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'

        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_filename, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Inicializando YouTube Downloader con cookies: {self.cookies_file}")

    def setup_directories(self):
        """Crea los directorios necesarios si no existen"""
        try:
            self.output_dir.mkdir(parents=True, exist_ok=True)
            self.logger.info(f"Directorio de salida configurado: {self.output_dir}")
        except Exception as e:
            self.logger.error(f"Error al crear directorio de salida: {e}")
            raise

    def validate_cookies(self):
        """
        Valida que el archivo de cookies exista y tenga el formato correcto

        Returns:
            bool: True si las cookies son válidas

        Raises:
            CookieValidationError: Si las cookies no son válidas
        """
        if not os.path.exists(self.cookies_file):
            raise CookieValidationError(
                f"Archivo de cookies no encontrado: {self.cookies_file}"
            )

        # Validar formato Netscape básico
        try:
            with open(self.cookies_file, 'r', encoding='utf-8') as f:
                first_lines = [f.readline() for _ in range(5)]
                if not any('# Netscape HTTP Cookie File' in line for line in first_lines):
                    raise CookieValidationError(
                        "El archivo de cookies no tiene el formato Netscape correcto"
                    )

                # Verificar que el archivo tenga contenido
                f.seek(0)
                content = f.read()
                if len(content.strip()) < 50:  # Archivo demasiado corto
                    raise CookieValidationError(
                        "El archivo de cookies parece estar vacío o incompleto"
                    )
        except UnicodeDecodeError:
            raise CookieValidationError(
                "Error al leer el archivo de cookies. Verifica la codificación del archivo."
            )
        except Exception as e:
            raise CookieValidationError(f"Error al validar cookies: {e}")

        self.logger.info("Validación de cookies exitosa")
        return True

    def get_ydl_options(self, format_quality='best'):
        """
        Configura las opciones de yt-dlp para descargar videos de YouTube
        con autenticación mediante cookies

        Args:
            format_quality (str): Calidad/formato del video deseado

        Returns:
            dict: Opciones de configuración para yt-dlp
        """
        return {
            'cookiefile': self.cookies_file,
            'outtmpl': str(self.output_dir / '%(title)s.%(ext)s'),
            'format': format_quality,
            'merge_output_format': 'mp4',
            'verbose': self.verbose,
            'quiet': not self.verbose,
            'progress_hooks': [self.progress_hook],
            'postprocessors': [{
                'key': 'FFmpegVideoConvertor',
                'preferedformat': 'mp4',
            }],
            'ignoreerrors': True,
            'retries': 3,
            'fragment_retries': 10,
            'extract_flat': False,
            'nocheckcertificate': True,  # Desactivar verificacion SSL
            # 'web' solo entrega formatos reales si se puede resolver el "n challenge"
            # con un runtime JS; se combina con 'tv' y 'web_safari' como respaldo.
            'extractor_args': {
                'youtube': {
                    'player_client': ['web', 'tv', 'web_safari'],
                }
            },
            # deno no viene instalado por defecto en este equipo; se habilita node
            # (ya presente en el sistema) para poder resolver los n-challenges de YouTube.
            'js_runtimes': {'node': {}},
        }

    def progress_hook(self, d):
        """Hook para mostrar progreso de descarga"""
        if d['status'] == 'downloading':
            percent = d.get('_percent_str', 'N/A')
            speed = d.get('_speed_str', 'N/A')
            eta = d.get('_eta_str', 'N/A')
            total_size = d.get('_total_bytes_str', 'N/A')
            downloaded = d.get('_downloaded_bytes_str', 'N/A')

            progress_line = (f"\r{Fore.CYAN}[*] Progreso: {percent} | "
                           f"Velocidad: {speed} | ETA: {eta} | "
                           f"Tamaño: {downloaded}/{total_size}{Style.RESET_ALL}")

            print(progress_line, end='', flush=True)

        elif d['status'] == 'finished':
            print(f"\n{Fore.GREEN}[OK] Descarga completada{Style.RESET_ALL}")
            self.logger.info("Descarga finalizada exitosamente")

    def format_duration(self, seconds):
        """Formatea duración en segundos a formato legible"""
        if seconds is None:
            return "Desconocida"

        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        seconds = seconds % 60

        if hours > 0:
            return f"{hours}h {minutes}m {seconds}s"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"

    def format_views(self, count):
        """Formatea número de vistas"""
        if count is None:
            return "N/A"

        if count >= 1_000_000:
            return f"{count / 1_000_000:.1f}M"
        elif count >= 1_000:
            return f"{count / 1_000:.1f}K"
        else:
            return f"{count:,}"

    def confirm_download(self):
        """Solicita confirmación al usuario antes de descargar"""
        try:
            response = input(f"\n{Fore.YELLOW}¿Deseas descargar este video? (s/n): {Style.RESET_ALL}").strip().lower()
            return response in ['s', 'si', 'sí', 'y', 'yes']
        except (EOFError, KeyboardInterrupt):
            print(f"\n{Fore.YELLOW}Descarga cancelada por el usuario{Style.RESET_ALL}")
            return False

    def download(self, url, no_confirmation=False, format_quality='best'):
        """
        Descarga un video de YouTube usando las cookies proporcionadas

        Args:
            url (str): URL del video de YouTube
            no_confirmation (bool): Saltar confirmación antes de descargar
            format_quality (str): Calidad/formato del video deseado

        Returns:
            dict: Información sobre el video descargado o error
        """
        try:
            with yt_dlp.YoutubeDL(self.get_ydl_options(format_quality)) as ydl:
                # Extraer información primero
                print(f"{Fore.CYAN}[INFO]  Extrayendo información del video...{Style.RESET_ALL}")

                try:
                    info = ydl.extract_info(url, download=False)
                except yt_dlp.utils.ExtractorError as e:
                    if "Sign in" in str(e) or "private" in str(e).lower():
                        raise PrivateVideoAccessError(
                            "No se puede acceder al video privado con las cookies actuales. "
                            "Las cookies pueden haber expirado o la cuenta no tiene acceso a este video."
                        )
                    raise

                if info is None:
                    # Con 'ignoreerrors' activo, yt-dlp devuelve None en lugar de
                    # lanzar una excepción cuando no logra extraer el video.
                    raise PrivateVideoAccessError(
                        "No se pudo extraer información del video. Las cookies pueden haber "
                        "expirado, sido rotadas por el navegador, o la cuenta no tiene acceso "
                        "a este video privado. Vuelve a exportar el archivo de cookies desde "
                        "un navegador donde hayas iniciado sesión y tengas acceso al video."
                    )

                title = info.get('title', 'Desconocido')
                duration = info.get('duration')
                views = info.get('view_count')
                uploader = info.get('uploader', 'Desconocido')
                upload_date = info.get('upload_date', 'Desconocido')

                print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
                print(f"{Fore.GREEN}[OK] Video encontrado: {title}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[INFO]  Duración: {self.format_duration(duration)}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[INFO]  Vistas: {self.format_views(views)}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[INFO]  Canal: {uploader}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[INFO]  Fecha: {upload_date}{Style.RESET_ALL}")
                print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")

                # Confirmar descarga
                if not no_confirmation and not self.confirm_download():
                    return {
                        'success': False,
                        'cancelled': True,
                        'message': 'Descarga cancelada por el usuario'
                    }

                print(f"{Fore.YELLOW}[*] Iniciando descarga...{Style.RESET_ALL}")
                self.logger.info(f"Iniciando descarga de: {title}")

                ydl.download([url])

                return {
                    'success': True,
                    'title': title,
                    'duration': duration,
                    'view_count': views,
                    'uploader': uploader,
                    'upload_date': upload_date
                }

        except PrivateVideoAccessError as e:
            self.logger.error(f"Error de acceso a video privado: {e}")
            return {
                'success': False,
                'error': 'private_video_access',
                'message': str(e)
            }

        except yt_dlp.utils.DownloadError as e:
            error_msg = f"Error de descarga: {str(e)}"
            self.logger.error(error_msg)
            return {
                'success': False,
                'error': 'download_error',
                'message': error_msg
            }

        except yt_dlp.utils.ExtractorError as e:
            error_msg = f"Error al extraer información: {str(e)}"
            self.logger.error(error_msg)
            return {
                'success': False,
                'error': 'extractor_error',
                'message': error_msg
            }

        except Exception as e:
            error_msg = f"Error inesperado: {str(e)}"
            self.logger.error(error_msg)
            return {
                'success': False,
                'error': 'unexpected_error',
                'message': error_msg
            }

    def download_playlist(self, playlist_url, no_confirmation=False, format_quality='best'):
        """
        Descarga todos los videos de una playlist privada

        Args:
            playlist_url (str): URL de la playlist de YouTube
            no_confirmation (bool): Saltar confirmación antes de descargar
            format_quality (str): Calidad/formato del video deseado

        Returns:
            dict: Información sobre la descarga de la playlist
        """
        try:
            print(f"{Fore.CYAN}[INFO]  Extrayendo información de la playlist...{Style.RESET_ALL}")

            with yt_dlp.YoutubeDL(self.get_ydl_options(format_quality)) as ydl:
                info = ydl.extract_info(playlist_url, download=False)

                if info is None:
                    return {
                        'success': False,
                        'error': 'playlist_access_error',
                        'message': (
                            'No se pudo extraer información de la playlist. Las cookies pueden '
                            'haber expirado o la cuenta no tiene acceso.'
                        )
                    }

                if 'entries' not in info:
                    return {
                        'success': False,
                        'error': 'invalid_playlist',
                        'message': 'La URL no parece ser una playlist válida'
                    }

                entries = info['entries']
                playlist_title = info.get('title', 'Playlist Desconocida')
                total_videos = len([e for e in entries if e is not None])

                print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
                print(f"{Fore.GREEN}[OK] Playlist encontrada: {playlist_title}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[INFO]  Total de videos: {total_videos}{Style.RESET_ALL}")
                print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")

                if not no_confirmation:
                    response = input(f"\n{Fore.YELLOW}¿Deseas descargar todos los videos de esta playlist? (s/n): {Style.RESET_ALL}").strip().lower()
                    if response not in ['s', 'si', 'sí', 'y', 'yes']:
                        return {
                            'success': False,
                            'cancelled': True,
                            'message': 'Descarga de playlist cancelada por el usuario'
                        }

                downloaded_count = 0
                failed_count = 0
                results = []

                print(f"\n{Fore.YELLOW}[*] Iniciando descarga de playlist...{Style.RESET_ALL}")

                for i, entry in enumerate(entries, 1):
                    if entry is None:
                        failed_count += 1
                        continue

                    video_url = entry.get('webpage_url') or entry.get('url')
                    video_title = entry.get('title', 'Video Desconocido')

                    print(f"\n{Fore.CYAN}[{i}/{total_videos}] Descargando: {video_title}{Style.RESET_ALL}")

                    result = self.download(video_url, no_confirmation=True, format_quality=format_quality)
                    results.append(result)

                    if result.get('success'):
                        downloaded_count += 1
                        print(f"{Fore.GREEN}[OK] Video {i}/{total_videos} descargado exitosamente{Style.RESET_ALL}")
                    else:
                        failed_count += 1
                        print(f"{Fore.RED}[ERROR] Error al descargar video {i}/{total_videos}{Style.RESET_ALL}")

                print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
                print(f"{Fore.GREEN}[OK] Descarga de playlist completada{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[INFO]  Videos descargados: {downloaded_count}/{total_videos}{Style.RESET_ALL}")
                if failed_count > 0:
                    print(f"{Fore.RED}[INFO]  Videos fallidos: {failed_count}{Style.RESET_ALL}")
                print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")

                return {
                    'success': True,
                    'playlist_title': playlist_title,
                    'total_videos': total_videos,
                    'downloaded_count': downloaded_count,
                    'failed_count': failed_count,
                    'results': results
                }

        except Exception as e:
            error_msg = f"Error al descargar playlist: {str(e)}"
            self.logger.error(error_msg)
            return {
                'success': False,
                'error': 'playlist_error',
                'message': error_msg
            }


def main():
    """Función principal del script"""
    parser = argparse.ArgumentParser(
        description='Descarga videos privados de YouTube usando cookies',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python youtube_downloader.py "https://youtube.com/watch?v=VIDEO_ID"
  python youtube_downloader.py "https://youtube.com/watch?v=VIDEO_ID" --cookies "cookies.txt"
  python youtube_downloader.py "https://youtube.com/watch?v=VIDEO_ID" --output-dir "mis_videos"
  python youtube_downloader.py "https://youtube.com/watch?v=VIDEO_ID" --no-confirmation
  python youtube_downloader.py "https://youtube.com/playlist?list=PLAYLIST_ID" --playlist
        """
    )

    parser.add_argument('url', help='URL del video o playlist de YouTube')
    parser.add_argument('--cookies', default='cookies/www.youtube.com.txt',
                       help='Ruta al archivo de cookies (default: cookies/www.youtube.com.txt)')
    parser.add_argument('--output-dir', default='downloads',
                       help='Directorio de salida para los videos (default: downloads)')
    parser.add_argument('--format', default='best',
                       help='Formato de video deseado (default: best)')
    parser.add_argument('--no-confirmation', action='store_true',
                       help='Saltar confirmación antes de descargar')
    parser.add_argument('--verbose', action='store_true',
                       help='Mostrar información detallada')
    parser.add_argument('--playlist', action='store_true',
                       help='Descargar toda la playlist en lugar de un solo video')

    args = parser.parse_args()

    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}YouTube Private Video Downloader{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")

    try:
        # Crear instancia del downloader
        downloader = YouTubeDownloader(
            cookies_file=args.cookies,
            output_dir=args.output_dir,
            verbose=args.verbose
        )

        # Determinar si es playlist o video individual
        if args.playlist or 'playlist' in args.url.lower():
            result = downloader.download_playlist(
                playlist_url=args.url,
                no_confirmation=args.no_confirmation,
                format_quality=args.format
            )
        else:
            result = downloader.download(
                url=args.url,
                no_confirmation=args.no_confirmation,
                format_quality=args.format
            )

        # Mostrar resultado final
        print(f"\n{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
        if result.get('success'):
            print(f"{Fore.GREEN}[OK] Operación completada exitosamente{Style.RESET_ALL}")
            if 'title' in result:
                print(f"{Fore.CYAN}[INFO]  Video: {result['title']}{Style.RESET_ALL}")
            if 'playlist_title' in result:
                print(f"{Fore.CYAN}[INFO]  Playlist: {result['playlist_title']}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[INFO]  Videos descargados: {result['downloaded_count']}/{result['total_videos']}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}[INFO]  Ubicación: {args.output_dir}{Style.RESET_ALL}")
        elif result.get('cancelled'):
            print(f"{Fore.YELLOW}⚠ Operación cancelada por el usuario{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}[ERROR] Error: {result.get('message', 'Error desconocido')}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}[INFO]  Revisa el archivo de log para más detalles{Style.RESET_ALL}")

        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")

        # Exit code apropiado
        sys.exit(0 if result.get('success') or result.get('cancelled') else 1)

    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}⚠ Operación cancelada por el usuario{Style.RESET_ALL}")
        sys.exit(130)
    except Exception as e:
        print(f"\n{Fore.RED}[ERROR] Error inesperado: {e}{Style.RESET_ALL}")
        sys.exit(1)


if __name__ == "__main__":
    main()