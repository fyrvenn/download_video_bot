#!/usr/bin/env python3

import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
import download
from urllib.parse import urlparse, parse_qs
import uuid
import re

import os
API_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=API_TOKEN)
dp = Dispatcher()


class CustomException(Exception):
    pass


def get_video(url, quality='best'):
    video_path = f'tmp/{uuid.uuid4()}'
    r, video_name, exts = download.download_by_url(url, video_path, quality)


    if r != 0:
        raise CustomException(f'Видео по адресу {types.Message} не найдено')

    video_path = f'{video_path}.{exts}'
    video_name = f'{video_name}.{exts}'

    if not os.path.exists(video_path):
        raise CustomException(f'Не удалось скачать видео\n{video_name}')

    filesize = os.path.getsize(video_path) / 1024 / 1024
    video = types.FSInputFile(video_path)

    print(f'Загружен видос: {video_name} размера {filesize} MB')
    return r, video_name, video_path, video


def is_url(text):
    return re.match(r'https?://', text) is not None


def clean_youtube_url(url):
    parsed = urlparse(url)
    qs = parse_qs(parsed.query)

    if "v" in qs:
        return f"https://www.youtube.com/watch?v={qs['v'][0]}"
    return url


def get_url(text):
    match = re.search(r'https?://\S+', text)
    if match:
        return clean_youtube_url(match.group(0))
    else:
        raise CustomException("⛔️ Вы прислали ссылку, которая не поддерживается ботом!")


def check_filesize(url):
    info = download.get_video_info(url)
    size = info.get("filesize") or info.get("filesize_approx")
    print(f'Предполагаемый размер видоса {size} MB')
    return size and size > 50 * 1024 * 1024


@dp.message(Command("start"))
async def send_welcome(message: types.Message):
    await message.reply("Ссылка на видео:")


@dp.message()  # Событие, которое запускается в ответ на любой текст, введённый пользователем.
async def handle_all(message: types.Message):
    if message.text:
        try:
            url = get_url(message.text)
            await message.answer("⏳ Скачиваю видео...")

            if check_filesize(url):
                await message.answer("Видео слишком большое для отправки 😢\nСкачиваю в более низком качестве.")
                quality = 'bv*[height<=144]+ba/b[height<=144]'
                r, video_name, video_path, video = get_video(url, quality)
                await message.answer_video(video=video, caption=f'Вот твоё видео 🎬:\n{video_name}')

            else:
                r, video_name, video_path, video = get_video(url)
                await message.answer_video(video=video, caption=f'Вот твоё видео 🎬:\n{video_name}')

            os.remove(video_path)
        except CustomException as ce:
            await message.answer(f'{ce}')
        except Exception as e:
            print(f'Произошла ошибка: {e}')
            await message.answer(f'Произошла ошибка')


async def main():
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())