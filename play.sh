#!/bin/zsh
set -e
ROOT="${0:A:h}"
CX="/Applications/Leisure/CrossOver.app/Contents/SharedSupport/CrossOver/bin"
export CX_BOTTLE_PATH="$ROOT/tools/bottles"
# Usage: ./play.sh [map] [full|window] [nolog] [debug]   no map = start menu, full = full screen (default), nolog = no player diary
# Full screen is 2560x1440 on the external monitor and every real pixel on the built-in display
# The words may come in any order; everything from the first + on goes to the game
DIARY=1 SIZE=full MAP="" DEBUG=0          # debug: page "Workshop" in the book, pictures per second
while (( $# )) && [[ "$1" != +* ]]; do
  case "$1" in
    nolog) DIARY=0 ;;
    debug|-debug) DEBUG=1 ;;
    full|window) SIZE="$1" ;;
    *) MAP="$1" ;;
  esac
  shift
done
# The player diary: one file per start in logs, newest name last
LOGFILE=""
if (( DIARY )); then
  LOGDIR="${DV_HOME:-$ROOT}/logs"
  mkdir -p "$LOGDIR"
  LOGFILE="$LOGDIR/$(date +%Y-%m-%d_%H-%M-%S).log"
fi
# One-time repair: drop settings left behind by automated tests, so the game defaults apply again
if [[ ! -e "$ROOT/home/.settings-repaired" ]]; then
  CFG="$ROOT/home/base/openjk_sp.cfg"
  [[ -e "$CFG" ]] && sed -i '' -E '/^seta (in_mouse|s_volume|s_musicvolume|cg_draw2D|cg_drawGun|cg_drawCrosshair|cg_drawFPS|com_maxfps) /d' "$CFG"
  touch "$ROOT/home/.settings-repaired"
fi
# There are only checkpoints: the keys of the original game for saving and loading are taken away
CFG="${DV_HOME:-$ROOT/home}/base/openjk_sp.cfg"; [[ -e "$CFG" ]] && sed -i '' -E '/^bind "[^"]+" "(uimenu ingame(load|save)menu|(save|load) quick)"/d' "$CFG"
cd "$ROOT/game"
AA=8
case "$SIZE" in
  window) SCREEN=(0 1440 810) ;;
  *) SCREEN=(1 2560 1440)
    BUILTIN=($("$ROOT/tools/screen_size" 2>/dev/null || true))
    if [[ "$BUILTIN[1]" == builtin ]]; then
      SCREEN=(1 $BUILTIN[2] $BUILTIN[3]) AA=2   # tiny pixels need little smoothing
      export DYLD_INSERT_LIBRARIES="$ROOT/tools/hidpi.dylib"
    fi ;;
esac
# The small HUD for the giants, the normal one everywhere else (the game would remember the last one)
# The start menu sets it for its levels itself (tools/make_menus.py)
HUD="ui/jahud.txt"; [[ "$MAP" == giants* ]] && HUD=1
START=(+set com_bootlogo 0); [[ -n "$MAP" ]] && START=(+set dv_loading "$MAP" +set dv_fresh 1 +devmap "$MAP")
# The menu shows a voice also before the first level has set one
VOICE=(); grep -q "^seta dv_voice " "${DV_HOME:-$ROOT/home}/base/openjk_sp.cfg" 2>/dev/null || VOICE=(+seta dv_voice irish)
DBG=(+set ui_menuFiles ui/menus.txt +set dv_debug 0); (( DEBUG )) && DBG=(+set ui_menuFiles ui/menus_debug.txt +set dv_debug 1 +set cg_drawFPS 1 +set dv_version workshop)
# What the game prints goes to the terminal and next to the diary
[[ -n "$LOGFILE" ]] && exec > >(tee "${LOGFILE%.log}.messages.txt") 2>&1
exec ./openjk_sp.arm64.app/Contents/MacOS/openjk_sp.arm64 -ApplePressAndHoldEnabled NO +set fs_basepath "$ROOT/game" +set fs_homepath "${DV_HOME:-$ROOT/home}" +set r_fullscreen $SCREEN[1] +set r_mode -1 +set r_customwidth $SCREEN[2] +set r_customheight $SCREEN[3] +set cg_fovAspectAdjust 1 +set r_ext_multisample $AA +set r_primitives 2 +set cg_shadows 3 +set r_DynamicGlow 1 +set r_DynamicGlowWidth 960 +set r_DynamicGlowHeight 540 +set r_ext_compress_textures 0 +set cg_thirdPerson 0 +set sv_cheats 1 +set dv_log "$LOGFILE" +set cg_hudFiles "$HUD" $VOICE $DBG $START "$@"
