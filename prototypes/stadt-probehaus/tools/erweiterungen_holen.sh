#!/bin/bash
# Holt die Godot-Erweiterungen nach addons/ (feste Versionen, Prüfsumme, nur Windows und Linux). Sie liegen nicht im Git.
set -e
P=$(cd "$(dirname "$0")/.." && pwd); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
hole() { # Adresse, Prüfsumme, Ordnername
  curl -sfL -o "$T/$3.zip" "$1"; echo "$2  $T/$3.zip" | sha256sum -c -
  mkdir -p "$T/$3" "$P/addons"; unzip -q "$T/$3.zip" -d "$T/$3"
  local q; q=$(find "$T/$3" -type d -path "*addons/$3" | head -1)
  rm -rf "${P:?}/addons/$3"; cp -r "$q" "$P/addons/$3"
  find "$P/addons/$3/bin" -depth \( -name '*android*' -o -name '*ios*' -o -name '*web*' -o -name '*macos*' \) -exec rm -rf {} +
}
hole https://github.com/TokisanGames/Terrain3D/releases/download/v1.1.0-stable/Terrain3D_v1.1.0-stable.zip 51b78bc758f5759cbc8eaaab14e5cf4e8661717e265fdd760f5abf945f15b243 terrain_3d
hole https://github.com/effekseer/EffekseerForGodot4/releases/download/1.80.5.1/EffekseerForGodot4-180_5_1.zip 1a4987f748156b4707659e9b96b9e28dad42614e2862dc63ec0da8408e089cb6 effekseer
cp "$T"/effekseer/*/LICENSE "$P/addons/effekseer/LICENSE.txt"
