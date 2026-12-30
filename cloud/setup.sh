#!/usr/bin/env bash
# Prepares a fresh Claude cloud session (Ubuntu, no graphics card). Safe to run again. Then:  source cloud/env.sh
# "bash cloud/setup.sh --cartoon" prepares only what the cartoon videos need (faster).
# Only uses the Ubuntu package servers, PyPI and GitHub, which cloud sessions can reach by default.
set -e
cd "$(dirname "$0")/.."
PKGS="ffmpeg libegl1 libgl1 libgl1-mesa-dri libgles2 mesa-vulkan-drivers libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6"
SUDO=""; [ "$(id -u)" = 0 ] || SUDO="sudo"
if ! dpkg -s $PKGS >/dev/null 2>&1; then
  $SUDO apt-get install -y -q $PKGS >/dev/null 2>&1 || { $SUDO apt-get update -q >/dev/null; $SUDO apt-get install -y -q $PKGS >/dev/null; }
fi
if [ ! -x "$HOME/town-venv/bin/python" ]; then
  if command -v python3.13 >/dev/null; then python3.13 -m venv "$HOME/town-venv"
  else python3 -m pip install -q --break-system-packages uv && python3 -m uv venv -q --seed -p 3.13 "$HOME/town-venv"; fi
fi
BPY="bpy==5.3.1"; [ "$1" = "--cartoon" ] && BPY=""   # cartoons need no Blender
"$HOME/town-venv/bin/python" -m pip install -q $BPY -r requirements.txt kokoro-onnx
[ -f settings.json ] || cp cloud/settings.json settings.json
"$HOME/town-venv/bin/python" -c "import sys; sys.path.insert(0,'audio_tools'); import make_voice; make_voice.kokoro_download()"
if [ "$1" = "--cartoon" ]; then (cd cartoon/kit && npm install --no-audit --no-fund >/dev/null 2>&1) && node --version
else "$HOME/town-venv/bin/python" cloud/blender; fi
echo "SETUP OK"
