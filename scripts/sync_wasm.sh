#!/usr/bin/env bash
#
# sync_wasm.sh — vendor wasm-bindgen outputs from the iyou_name repo.
#
# Copies the compiled namecharts-core WASM bundle (JS glue + binary) into
# src/namecharts_dotorg/static/wasm/. Override the source directory with:
#   IYOU_NAME_WASM=/path/to/wasm scripts/sync_wasm.sh
#
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEFAULT_SRC="$ROOT/../iyou_name/crates/namecharts_dotorg/src/namecharts_dotorg/static/wasm"
SRC="${IYOU_NAME_WASM:-$DEFAULT_SRC}"
DEST="$ROOT/src/namecharts_dotorg/static/wasm"

if [ ! -f "$SRC/namecharts_core.js" ] || [ ! -f "$SRC/namecharts_core_bg.wasm" ]; then
  echo "ERROR: wasm-bindgen outputs not found in $SRC" >&2
  echo "Build them inside iyou_name/crates/namecharts-core:" >&2
  echo "  wasm-pack build --target web --release --features wasm" >&2
  echo "then copy the emitted files as namecharts_core.js and" >&2
  echo "namecharts_core_bg.wasm into:" >&2
  echo "  $SRC" >&2
  echo "or point IYOU_NAME_WASM at the directory containing them." >&2
  exit 1
fi

mkdir -p "$DEST"
cp "$SRC/namecharts_core.js" "$SRC/namecharts_core_bg.wasm" "$DEST/"
echo "Synced wasm assets:"
echo "  $DEST/namecharts_core.js"
echo "  $DEST/namecharts_core_bg.wasm"