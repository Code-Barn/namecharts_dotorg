#!/usr/bin/env bash
#
# build_css.sh — compile Tailwind CSS with the standalone CLI.
#
# Downloads the Tailwind CSS v3 standalone binary on first use (cached in
# .bin/), then emits src/namecharts_dotorg/static/css/output.css.
#
# Usage:
#   scripts/build_css.sh                 # production build (minified)
#   TAILWIND_WATCH=1 scripts/build_css.sh  # watch mode
#
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIN_DIR="$ROOT/.bin"
TAILWIND_VERSION="${TAILWIND_VERSION:-v3.4.17}"

case "$(uname -s)-$(uname -m)" in
  Darwin-x86_64)  TAILWIND_BIN="tailwindcss-macos-x64" ;;
  Darwin-arm64)   TAILWIND_BIN="tailwindcss-macos-arm64" ;;
  Linux-x86_64)   TAILWIND_BIN="tailwindcss-linux-x64" ;;
  Linux-arm64)    TAILWIND_BIN="tailwindcss-linux-arm64" ;;
  *) echo "Unsupported platform: $(uname -s)-$(uname -m)" >&2; exit 1 ;;
esac

BIN_PATH="$BIN_DIR/$TAILWIND_BIN"

if [ ! -x "$BIN_PATH" ]; then
  mkdir -p "$BIN_DIR"
  URL="https://github.com/tailwindlabs/tailwindcss/releases/download/${TAILWIND_VERSION}/${TAILWIND_BIN}"
  echo "Downloading Tailwind CLI from $URL"
  curl -fsSL "$URL" -o "$BIN_PATH"
  chmod +x "$BIN_PATH"
fi

INPUT="$ROOT/src/namecharts_dotorg/static/css/input.css"
OUTPUT="$ROOT/src/namecharts_dotorg/static/css/output.css"

if [ "${TAILWIND_WATCH:-0}" = "1" ]; then
  "$BIN_PATH" -c "$ROOT/tailwind.config.js" -i "$INPUT" -o "$OUTPUT" --watch
else
  "$BIN_PATH" -c "$ROOT/tailwind.config.js" -i "$INPUT" -o "$OUTPUT" --minify
fi