#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

echo "==> Building packs & GitHub Pages site..."
python3 build.py

echo "==> Running automated tests..."
python3 -m unittest discover -s tests -v

if git status --porcelain | grep -q .; then
  MSG="${1:-Update Shaman ForeverAuras HUD pack}"
  git add -A
  git commit -m "$MSG"
fi

echo "==> Pushing to sanke46/shaman-foreverauras (main)..."
env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY -u http_proxy -u https_proxy -u all_proxy \
  git push origin main

echo "==> Done! Live page: https://sanke46.github.io/shaman-foreverauras/"
