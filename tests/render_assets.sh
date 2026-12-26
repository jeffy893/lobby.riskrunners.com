#!/bin/bash
# Render the share image, icons and video poster from the SVG sources (needs Google Chrome).
set -e
cd "$(dirname "$0")/.."
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
T=$(mktemp -d)
shot() {  # svg width height out(absolute) [background]
  printf '<html><body style="margin:0;background:%s"><img src="file://%s" width="%s" height="%s" style="display:block"></body></html>' \
    "${5:-transparent}" "$PWD/$1" "$2" "$3" > "$T/p.html"
  "$C" --headless=new --disable-gpu --hide-scrollbars --default-background-color=00000000 --window-size="$2,$3" \
    --screenshot="$4" "file://$T/p.html" >/dev/null 2>&1
}
shot lobby-logo.svg 1200 630 "$PWD/lobby-logo.png" "#ffffff"
shot lobby-icon.svg 512 512 "$PWD/lobby-icon.png"
shot lobby-icon.svg 180 180 "$PWD/apple-touch-icon.png" "#0f1f3d"
shot lobby-icon.svg 64 64 "$PWD/favicon.png"
mkdir -p media
shot lobby-logo.svg 1280 672 "$T/poster.png" "#ffffff"
sips -s format jpeg -s formatOptions 85 -c 720 1280 "$T/poster.png" --out media/poster.jpg >/dev/null
rm -rf "$T"
ls -la lobby-logo.png lobby-icon.png apple-touch-icon.png favicon.png media/poster.jpg
