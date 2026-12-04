#!/usr/bin/env bash
# Screenshot one or more example posters at 2x.
#   ./tooling/render.sh examples/mono-brutalist/01.html out/x.png
set -euo pipefail
CH="${CHROME:-/c/Program Files/Google/Chrome/Application/chrome.exe}"
SRC="$1"; DST="${2:-out/$(basename "${1%.html}").png}"
mkdir -p "$(dirname "$DST")"
"$CH" --headless=new --disable-gpu --hide-scrollbars --no-first-run --disable-extensions \
  --force-device-scale-factor=2 --window-size=1100,1400 --virtual-time-budget=3500 \
  --screenshot="$(cygpath -w "$PWD/$DST")" "file:///$(cygpath -m "$PWD")/$SRC" >/dev/null 2>&1
echo "$DST"
