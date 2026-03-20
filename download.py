#! /usr/bin/python3

import yt_dlp

def get_video_info(url):
    with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        return ydl.extract_info(url, download=False)


def download_by_url(url, path, quality):
    ydl_opts = {
        'outtmpl': f'{path}.%(ext)s',  # имя файла
        'format': quality,  # качество
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        r = ydl.download([url])
        info = ydl.extract_info(url)
        title = info.get("title")
        ext = info.get("ext")

    return r, f'{title}', f'{ext}'
