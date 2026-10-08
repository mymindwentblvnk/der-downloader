# der-downloader: YouTube -> MP3 mit yt-dlp
#
#   make video URL="https://www.youtube.com/watch?v=..."
#   make playlist URL="https://www.youtube.com/playlist?list=..."
#
# RUNNER=uv|docker wählt die Laufzeit. Standard: uv, falls uv und ffmpeg
# lokal installiert sind, sonst docker.

RUNNER ?= $(shell command -v uv >/dev/null 2>&1 && command -v ffmpeg >/dev/null 2>&1 && echo uv || echo docker)
OUTPUT_DIR ?= downloads

IMAGE := der-downloader
CACHE_VOLUME := der-downloader-cache

ifeq ($(RUNNER),uv)
UV_RUN := OUTPUT_DIR='$(OUTPUT_DIR)' uv run
else ifeq ($(RUNNER),docker)
UV_RUN := docker run --rm -v $(CACHE_VOLUME):/cache -v '$(abspath $(OUTPUT_DIR))':/downloads $(IMAGE)
else
$(error RUNNER muss "uv" oder "docker" sein, nicht "$(RUNNER)")
endif

.DEFAULT_GOAL := help
.PHONY: help video playlist update build require-url clean

help: ## Diese Hilfe anzeigen
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  make %-10s %s\n", $$1, $$2}'
	@echo "\n  Aktueller RUNNER: $(RUNNER) (überschreiben mit RUNNER=uv|docker)"

video: require-url update ## Video als MP3 laden:      make video URL="..."
	$(UV_RUN) --script downloader.py video '$(URL)'

playlist: require-url update ## Playlist als MP3s laden:  make playlist URL="..."
	$(UV_RUN) --script downloader.py playlist '$(URL)'

update: build ## yt-dlp auf die neueste Version bringen
	@mkdir -p '$(OUTPUT_DIR)'
	$(UV_RUN) --upgrade --script downloader.py --version

build:
ifeq ($(RUNNER),docker)
	docker build --quiet -t $(IMAGE) .
endif

require-url:
	@test -n '$(URL)' || { echo 'Fehler: URL fehlt, z.B. make $(firstword $(MAKECMDGOALS)) URL="https://..."'; exit 1; }

clean: ## Docker-Image und yt-dlp-Cache entfernen
	-docker rmi $(IMAGE)
	-docker volume rm $(CACHE_VOLUME)
