#!/bin/zsh
set -e
ROOT="${0:A:h}"
CX="/Applications/Leisure/CrossOver.app/Contents/SharedSupport/CrossOver/bin"
export CX_BOTTLE_PATH="$ROOT/tools/bottles"
MAP="${1:-village}"
# Usage: ./edit.sh [map]   opens the map in Radiant
exec "$CX/wine" --bottle radiant "$ROOT/tools/radiant/radiant.exe" -global-gamefile ja.game -global-gamePrompt false -ja.game-EnginePath "Z:$ROOT/game/" -ja.game-InstalledDevFilesPath "Z:$ROOT/game/" "Z:$ROOT/game/base/maps/$MAP.map"
