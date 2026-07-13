import asyncio
import os
import sqlite3
import yt_dlp
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

TOKEN = "8761549497:AAEtl7E_mjskOON32rJq4Yb7FAT_oF0h1jI"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- Логика базы данных ---
def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY)')
    conn.commit()
    conn.close()

def add_user(user_id):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('INSERT OR IGNORE INTO users (user_id) VALUES (?)', (user_id,))
    conn.commit()
    conn.close()

def get_stats():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM users')
    count = cursor.fetchone()[0]
    conn.close()
    return count

init_db()
# --------------------------

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    add_user(message.from_user.id)
    await message.answer("Привет! Пришли название трека, я найду его в SoundCloud и пришлю файлом.")

@dp.message(Command("stats"))
async def cmd_stats(message: types.Message):
    count = get_stats()
    await message.answer(f"📊 Всего пользователей в боте: {count}")

@dp.message()
async def download_music(message: types.Message):
    await message.answer("🔍 Ищу в SoundCloud...")
    
    try:
        ydl_opts = {
            'format': 'bestaudio',
            'outtmpl': 'music.mp3',
            'noplaylist': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"scsearch1:{message.text}", download=True)
            video = info['entries'][0]
            filename = ydl.prepare_filename(video)
        
        audio = types.FSInputFile(filename)
        await message.answer_audio(audio, title=video.get('title'), performer=video.get('uploader'))
        
        if os.path.exists(filename):
            os.remove(filename)
            
    except Exception as e:
        await message.answer(f"Не удалось найти трек или ошибка скачивания: {e}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())