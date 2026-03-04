import asyncio
import logging
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters.command import Command
from aiogram.types import FSInputFile

from config import BOT_TOKEN
from downloader import download_video

# Включаем логирование
logging.basicConfig(level=logging.INFO)

# Инициализируем бота и диспетчер
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Привет! Я бот для скачивания видео с TikTok, YouTube и Instagram.\n"
        "Просто отправь мне ссылку на видео, и я постараюсь его скачать!"
    )

@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    await message.answer(
        "Отправьте боту ссылку на видео (TikTok, YouTube, Reels).\n"
        "Бот скачает видео и отправит его вам в виде файла."
    )

@dp.message(F.text)
async def handle_url(message: types.Message):
    url = message.text.strip()
    
    if not url.startswith("http://") and not url.startswith("https://"):
        await message.answer("Пожалуйста, отправьте корректную ссылку.")
        return

    wait_msg = await message.answer("⏳ Начинаю скачивание видео. Пожалуйста, подождите...")
    
    try:
        videopath = await download_video(url)
        
        if videopath and os.path.exists(videopath):
            video = FSInputFile(videopath)
            
            # Отправляем видео и удаляем сообщение "Подождите"
            await message.answer_video(video=video, caption="Вот ваше видео! 🎬")
            
            # Очищаем временный локальный файл
            try:
                os.remove(videopath)
            except Exception as e:
                logging.error(f"Error deleting temporary file {videopath}: {e}")
                
        else:
            await message.answer("❌ Не удалось скачать видео по этой ссылке. Возможно, она недоступна, приватна или формат не поддерживается (попробуйте публичное видео).")
    
    except Exception as e:
        logging.error(f"Error processing url {url}: {e}")
        await message.answer("❌ Произошла ошибка при обработке вашей ссылки.")
    finally:
        # Пытаемся удалить сообщение "Подождите", если оно еще висит
        try:
            await wait_msg.delete()
        except:
            pass

async def main():
    # Запускаем поллинг бота
    logging.info("Starting bot...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
