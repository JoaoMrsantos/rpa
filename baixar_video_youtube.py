"""Baixa vídeos (ou só o áudio) do YouTube usando yt-dlp.

Instalação:
    pip install -U "yt-dlp[default]"
    ffmpeg no PATH (necessário para MP3 e para qualidades altas)
    Deno ou Node.js 22+ no PATH (o yt-dlp usa para ler os formatos do YouTube)

Uso:
    python baixar_video_youtube.py URL
    python baixar_video_youtube.py URL -q 720
    python baixar_video_youtube.py URL --audio
    python baixar_video_youtube.py URL --playlist -o meus_videos
"""

import argparse
import shutil
import sys
from pathlib import Path

from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError


def montar_opcoes(pasta, qualidade=None, audio=False, playlist=False):
    tem_ffmpeg = shutil.which("ffmpeg") is not None
    opcoes = {
        "outtmpl": str(Path(pasta) / "%(title).150B [%(id)s].%(ext)s"),
        "noplaylist": not playlist,
        "js_runtimes": {"deno": {}, "node": {}},
    }

    if audio:
        if not tem_ffmpeg:
            raise RuntimeError("Instale o ffmpeg para converter o áudio em MP3.")
        opcoes["format"] = "bestaudio/best"
        opcoes["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ]
        return opcoes

    if tem_ffmpeg:
        # O YouTube separa vídeo e áudio nas qualidades altas; o ffmpeg junta os dois.
        opcoes["format"] = "bestvideo*+bestaudio/best"
        opcoes["merge_output_format"] = "mp4"
    else:
        print("Aviso: ffmpeg não encontrado, a qualidade será limitada.", file=sys.stderr)
        opcoes["format"] = "best"

    # "res" escolhe a maior resolução até o limite pedido; depois, prefere MP4.
    resolucao = f"res:{qualidade}" if qualidade else "res"
    opcoes["format_sort"] = [resolucao, "ext:mp4:m4a"]
    return opcoes


def baixar(url, pasta="downloads", qualidade=None, audio=False, playlist=False):
    with YoutubeDL(montar_opcoes(pasta, qualidade, audio, playlist)) as ydl:
        ydl.extract_info(url, download=True)


def main():
    parser = argparse.ArgumentParser(description="Baixa vídeos do YouTube.")
    parser.add_argument("url", nargs="?", help="link do vídeo ou da playlist")
    parser.add_argument("-o", "--pasta", default="downloads", help="pasta de destino")
    parser.add_argument("-q", "--qualidade", type=int, help="altura máxima, ex.: 720 ou 1080")
    parser.add_argument("--audio", action="store_true", help="baixa só o áudio, em MP3")
    parser.add_argument("--playlist", action="store_true", help="baixa a playlist inteira")
    args = parser.parse_args()

    url = args.url or input("Cole o link do vídeo: ").strip()
    if not url:
        parser.error("informe o link do vídeo")

    try:
        baixar(url, args.pasta, args.qualidade, args.audio, args.playlist)
    except (DownloadError, RuntimeError) as erro:
        sys.exit(f"Não foi possível baixar: {erro}")
    print(f"Concluído! Arquivos em: {Path(args.pasta).resolve()}")


if __name__ == "__main__":
    main()
