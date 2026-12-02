# /// script
# requires-python = ">=3.10"
# dependencies = ["yt-dlp[default]"]
# ///
"""Kleiner Wrapper um yt-dlp: YouTube-Videos und -Playlists als MP3 laden."""

import argparse
import os
import re
import sys
from datetime import date
from pathlib import Path

import yt_dlp
from yt_dlp.postprocessor import PostProcessor
from yt_dlp.version import __version__ as YTDLP_VERSION

# Jeder Tag bekommt einen eigenen Unterordner, z.B. downloads/2026-12-02/.
OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", "downloads")) / date.today().isoformat()

BASE_OPTIONS = {
    "format": "bestaudio/best",
    "writethumbnail": True,
    "postprocessors": [
        # 320 kbit/s CBR ist das Maximum, das MP3 hergibt.
        {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "320"},
        {"key": "FFmpegThumbnailsConvertor", "format": "jpg"},
        {"key": "FFmpegMetadata"},
        {"key": "EmbedThumbnail"},
    ],
}

ARTIST_TITLE = re.compile(r"^(?P<artist>.+?)\s+[-–—]\s+(?P<title>.+)$")
# Zusätze wie "(Official Video)" oder "[Lyrics]" gehören nicht in den Titel-Tag.
# Ebenso wenig eine vorangestellte Nummer wie in "3.Interpret - Titel".
TITLE_NOISE = re.compile(
    r"^\d+\s*[.)]\s*"
    r"|\s*[(\[][^)\]]*\b(official|video|audio|lyrics?|visuali[sz]er|hd|hq|4k)\b[^)\]]*[)\]]",
    re.IGNORECASE,
)


class Id3Tags(PostProcessor):
    """Legt die ID3-Tags fest; FFmpegMetadata schreibt die meta_*-Felder in die Datei."""

    def run(self, info):
        artist, title = info.get("artist"), info.get("track")
        if not (artist and title):
            # Ohne Musik-Metadaten von YouTube steckt der Interpret meist im Videotitel.
            video_title = TITLE_NOISE.sub("", info.get("title") or "").strip()
            parsed = ARTIST_TITLE.match(video_title)
            channel = (info.get("channel") or info.get("uploader") or "").removesuffix(" - Topic")
            artist = artist or (parsed["artist"] if parsed else channel)
            title = title or (parsed["title"] if parsed else video_title)
        info["meta_artist"], info["meta_title"] = artist, title

        if info.get("playlist_index"):
            # Album = Playlist, damit Player die Lieder wie den Ordner gruppieren und sortieren.
            info["meta_album"] = info.get("playlist_title")
            info["meta_track"] = f"{info['playlist_index']}/{info.get('playlist_count') or info.get('n_entries')}"
        return [], info


def download(url: str, options: dict) -> int:
    with yt_dlp.YoutubeDL({**BASE_OPTIONS, **options}) as ydl:
        ydl.add_post_processor(Id3Tags(), when="pre_process")
        return ydl.download([url])


def download_video(url: str) -> int:
    return download(url, {
        "noplaylist": True,
        "outtmpl": str(OUTPUT_DIR / "%(title)s.%(ext)s"),
    })


def download_playlist(url: str) -> int:
    finished = []
    status = download(url, {
        "yes_playlist": True,
        # Einzelne nicht verfügbare Videos sollen nicht die ganze Playlist abbrechen.
        "ignoreerrors": True,
        "outtmpl": {
            "default": str(OUTPUT_DIR / "%(playlist_title)s" / "%(title)s.%(ext)s"),
            # Das Vorschaubild der Playlist selbst soll nicht im Ordner landen.
            "pl_thumbnail": "",
        },
        "progress_hooks": [lambda d: d["status"] == "finished" and finished.append(d["filename"])],
    })
    if status and finished:
        print(f"\n{len(finished)} Lieder geladen, einige Videos wurden übersprungen (siehe ERROR-Zeilen oben).")
        return 0
    return status


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=f"yt-dlp {YTDLP_VERSION}")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (("video", "Einzelnes Video als MP3"), ("playlist", "Ganze Playlist als MP3s")):
        commands.add_parser(name, help=text).add_argument("url")
    args = parser.parse_args()

    handler = download_video if args.command == "video" else download_playlist
    return handler(args.url)


if __name__ == "__main__":
    sys.exit(main())
