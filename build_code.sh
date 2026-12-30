#!/bin/zsh
# Rebuilds the game code (AI, rules) and installs it into this project only
set -e
ROOT="${0:A:h}"
cmake --build "$ROOT/code/OpenJK/build" -j 12
# a new file takes the place of the old one: writing into a file that a running game uses makes macOS stop every later game
cp "$ROOT/code/OpenJK/build/code/game/jagamearm64.dylib" "$ROOT/game/base/jagamearm64.dylib.new" && mv "$ROOT/game/base/jagamearm64.dylib.new" "$ROOT/game/base/jagamearm64.dylib"
"$ROOT/code/save_patch.sh"   # our changes to the engine, for git
