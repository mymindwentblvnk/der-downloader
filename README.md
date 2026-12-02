# der-downloader

Kleiner Wrapper um [yt-dlp](https://github.com/yt-dlp/yt-dlp), der YouTube-Videos und -Playlists als MP3 (320 kbit/s) lädt und mit ID3-Tags samt Cover versieht. Bedient wird er über das Makefile.

## Benutzung

```sh
make video URL="https://www.youtube.com/watch?v=..."        # -> downloads/<Datum>/<Titel>.mp3
make playlist URL="https://www.youtube.com/playlist?list=..." # -> downloads/<Datum>/<Playlist-Name>/<Titel>.mp3
make update                                                  # nur yt-dlp aktualisieren
make help
```

Jeder Download aktualisiert zuerst yt-dlp auf die neueste Version.

## Laufzeit: uv oder Docker

`RUNNER` wählt die Laufzeit, z.B. `make video RUNNER=docker URL="..."`.

- `docker`: braucht nur Docker. ffmpeg und deno stecken im Image.
- `uv`: braucht lokal `uv`, `ffmpeg` und `deno` (`brew install uv ffmpeg deno`).

Ohne Angabe wird `uv` genommen, wenn `uv` und `ffmpeg` installiert sind, sonst `docker`.

Downloads landen in einem Unterordner mit dem heutigen Datum (`JJJJ-MM-TT`), z.B. `downloads/2026-12-02/`. Der Basisordner lässt sich mit `OUTPUT_DIR=/pfad` ändern.
