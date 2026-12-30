#!/bin/zsh
# Makes a fresh copy of this project ready: fetches OpenJK and puts our changes in, builds engine and game, paints the menus.
# Usage: ./setup.sh <folder with assets0.pk3 to assets3.pk3 of your Jedi Academy>
# Needs a Mac with an Apple chip, the command line tools of Xcode (xcode-select --install), cmake and Python 3.11 or newer
# Can be started again at any time, it goes on where something is missing
set -e
ROOT="${0:A:h}"; cd "$ROOT"
LOG="$ROOT/setup.log"; : > "$LOG"
quiet() { "$@" >> "$LOG" 2>&1 || { echo "This did not work: $*"; tail -15 "$LOG"; exit 1; }; }
[[ "$(uname -m)" == arm64 ]] || { echo "This needs a Mac with an Apple chip."; exit 1; }
for t in git clang swiftc cmake python3; do command -v $t > /dev/null || { echo "$t is missing"; exit 1; }; done
echo "1. your Jedi Academy"
for i in 0 1 2 3; do
  F="game/base/assets$i.pk3"; [[ -e "$F" ]] && continue
  [[ -n "$1" && -e "$1/assets$i.pk3" ]] || { echo "assets$i.pk3 is missing. Usage: ./setup.sh <folder with assets0.pk3 to assets3.pk3>"; exit 1; }
  ln -sf "${1:A}/assets$i.pk3" "$F"
done
echo "2. Python"
[[ -x tools/venv/bin/python ]] || python3 -m venv tools/venv
tools/venv/bin/python -c 'import PIL, numpy, scipy' 2>/dev/null || quiet tools/venv/bin/python -m pip install -q pillow numpy scipy          # tools/requirements.txt is the full list, with Blender (bpy, Python 3.11 only) for new models
echo "3. OpenJK with our changes"
if [[ ! -d code/OpenJK ]]; then
  git clone -q https://github.com/JACoders/OpenJK.git code/OpenJK.new; git -C code/OpenJK.new checkout -q "$(awk 'NR==1 {print $2}' code/openjk.patch)"
  git -C code/OpenJK.new apply --whitespace=nowarn "$ROOT/code/openjk.patch"; mv code/OpenJK.new code/OpenJK
fi
echo "4. window, keyboard, sound (SDL)"
[[ -d tools/installer/sdl/dev ]] || quiet tools/installer/build_sdl.sh
[[ -e tools/hidpi.dylib ]] || clang -arch arm64 -dynamiclib -undefined dynamic_lookup -o tools/hidpi.dylib tools/hidpi.c
[[ -e tools/screen_size ]] || swiftc -O -o tools/screen_size tools/screen_size.swift
echo "5. engine and game"
quiet ./build_engine.sh
OFF=(); for t in SPEngine SPRdVanilla MPEngine MPGame MPCGame MPUI MPDed MPRdVanilla MPRend2 JK2SPEngine JK2SPGame JK2SPRdVanilla; do OFF+=(-DBuild$t=OFF); done
[[ -d code/OpenJK/build ]] || quiet cmake -S code/OpenJK -B code/OpenJK/build -DCMAKE_BUILD_TYPE=Release -DBuildSPGame=ON $OFF
quiet ./build_code.sh
echo "6. menus, and the figures of the parade out of your Jedi Academy"
quiet tools/venv/bin/python tools/make_menus.py
W="$(mktemp -d)"; { cat tools/installer/parade.swift; echo 'try makeParade(from: URL(fileURLWithPath: CommandLine.arguments[1]), to: URL(fileURLWithPath: CommandLine.arguments[2]))'; } > "$W/main.swift"
quiet swiftc -O -o "$W/parade" "$W/main.swift"; quiet "$W/parade" game/base game/base/dv_parade.pk3
M=(); for m in village giants empire island demo payday2 village_end; do [[ -e game/base/maps/$m.bsp ]] || M+=($m); done
if (( ${#M} )); then echo "Ready, only maps are missing: $M. Unpack only-for-developers-maps.zip in game/base, or compile them with ./build.sh"; else echo "Ready: ./play.sh starts the game, tools/installer/make_installer.sh <folder> packs the app"; fi
