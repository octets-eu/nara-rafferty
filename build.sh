#!/bin/zsh
set -e
ROOT="${0:A:h}"
CX="/Applications/Leisure/CrossOver.app/Contents/SharedSupport/CrossOver/bin"
export CX_BOTTLE_PATH="$ROOT/tools/bottles"
MAP="${1:-village}"
# Usage: ./build.sh [map] [final]   compiles game/base/maps/<map>.map
# Always stop the compiler, and the idle Wine helpers unless Radiant is open
WS="$CX/../lib/wine/../../bin/wineserver"
cleanup() {
  pkill -f 'tools.radiant.q3map2.exe' 2>/dev/null || true
  pgrep -f 'tools.radiant.radiant.exe' >/dev/null || WINEPREFIX="$CX_BOTTLE_PATH/radiant" "$WS" -k 2>/dev/null
  return 0
}
trap cleanup EXIT
trap 'cleanup; trap - EXIT; exit 130' INT TERM HUP
q3() { "$CX/wine" --bottle radiant "$ROOT/tools/radiant/q3map2.exe" "$@" -game ja -fs_basepath "Z:$ROOT/game" "Z:$ROOT/game/base/maps/$MAP.map" 2>/dev/null & wait $!; }
q3 -meta -samplesize 8
q3 -vis -fast
if [[ "$MAP" == giants* || "$MAP" == empire* || "$MAP" == island* ]]; then q3 -light -fast -bounce 0 -patchshadows $([[ "$2" == final ]] && echo -samples 2)   # night: bounced light costs an hour on the leaves and shows nothing
elif [[ "$2" == final ]]; then q3 -light -fast -fastbounce -bounce 2 -samples 3 -patchshadows -dirty -dirtdepth 90 -dirtscale 0.8; else q3 -light -fast -bounce 1 -patchshadows; fi
if [[ "$MAP" == island* ]]; then "$ROOT/tools/venv/bin/python" "$ROOT/tools/fix_ground.py" "$ROOT/game/base/maps/$MAP.bsp"; fi   # else no plants grow
