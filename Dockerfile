FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim

# ffmpeg wandelt nach MP3, deno braucht yt-dlp für YouTubes JavaScript-Challenges.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*
COPY --from=denoland/deno:bin /deno /usr/local/bin/deno

# yt-dlp selbst liegt im uv-Cache (Volume), damit es ohne Rebuild aktualisiert werden kann.
ENV UV_CACHE_DIR=/cache \
    UV_LINK_MODE=copy \
    OUTPUT_DIR=/downloads

WORKDIR /app
COPY downloader.py .

ENTRYPOINT ["uv", "run"]
