# source this in every new shell, from the project folder
export PATH="$PWD/cloud:$HOME/town-venv/bin:$PATH"
export TOWN_CLOUD=1 TOWN_FPS=12
export TOON_CHROME="$(command -v google-chrome || command -v google-chrome-stable || command -v chromium || command -v chromium-browser || true)"
