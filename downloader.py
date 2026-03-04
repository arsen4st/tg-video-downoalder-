import os
import uuid
import asyncio
import yt_dlp
import logging

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

async def download_video(url: str) -> str:
    """
    Скачивает видео по ссылке (YouTube, TikTok, Instagram и др.) 
    возвращает путь к скачанному файлу.
    """
    # Генерируем уникальное имя файла
    filename = os.path.join(DOWNLOAD_DIR, f"{uuid.uuid4()}.mp4")
    
    ydl_opts = {
        'format': 'best[ext=mp4]/best',
        'outtmpl': filename,
        'quiet': True,
        'no_warnings': True,
        'geo_bypass': True,
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://www.tiktok.com/',
        },
    }

    loop = asyncio.get_running_loop()
    try:
        # Запускаем синхронную блокирующую загрузку в отдельном потоке (executor)
        await loop.run_in_executor(None, _download_sync, ydl_opts, url)
        
        # yt-dlp мог добавить расширение, если оно отличается, проверяем:
        if os.path.exists(filename):
            return filename
        else:
            base = os.path.splitext(os.path.basename(filename))[0]
            for f in os.listdir(DOWNLOAD_DIR):
                if f.startswith(base):
                    return os.path.join(DOWNLOAD_DIR, f)
            return None
    except Exception as e:
        logging.error(f"Error downloading {url}: {e}")
        return None

def _download_sync(opts, url):
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])
