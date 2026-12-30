#!/bin/zsh
# Rebuilds the engine itself (needed for Nara Rafferty: the stock one has too little memory for hits on large figures) and installs it into this project only
# SDL: from tools/installer/build_sdl.sh, else from Homebrew for the headers; the app keeps its own SDL libraries. The first engine is kept as openjk_sp.arm64.stock
set -e
ROOT="${0:A:h}"
SRC="$ROOT/code/OpenJK" APP="$ROOT/game/openjk_sp.arm64.app"
OFF=(); for t in SPGame MPEngine MPGame MPCGame MPUI MPDed MPRdVanilla MPRend2 JK2SPEngine JK2SPGame JK2SPRdVanilla; do OFF+=(-DBuild$t=OFF); done
SDLDIR="$ROOT/tools/installer/sdl"; [[ -d "$SDLDIR/dev" ]] && OFF+=(-DCMAKE_PREFIX_PATH="$SDLDIR/dev")
if [[ ! -d "$APP/Contents/MacOS" ]]; then mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Frameworks"; cp "$SDLDIR"/*.dylib "$APP/Contents/Frameworks/"          # a fresh copy of the project has no engine yet
  printf '<?xml version="1.0" encoding="UTF-8"?>\n<plist version="1.0"><dict><key>CFBundleExecutable</key><string>openjk_sp.arm64</string><key>CFBundleIdentifier</key><string>eu.octets.nara-rafferty.workshop</string><key>CFBundlePackageType</key><string>APPL</string><key>NSHighResolutionCapable</key><true/></dict></plist>\n' > "$APP/Contents/Info.plist"; fi
cmake -S "$SRC" -B "$SRC/build_engine" -DCMAKE_BUILD_TYPE=Release -DBuildSPEngine=ON -DBuildSPRdVanilla=ON $OFF > /dev/null
cmake --build "$SRC/build_engine" -j 12 --target openjk_sp.arm64 rdsp-vanilla_arm64
NEW="$(find "$SRC/build_engine" -type f -name openjk_sp.arm64 -perm +111 | head -1)"
[[ -n "$NEW" ]]
KEEP="$ROOT/code/openjk_sp.arm64.stock"; [[ -e "$KEEP" || ! -e "$APP/Contents/MacOS/openjk_sp.arm64" ]] || cp "$APP/Contents/MacOS/openjk_sp.arm64" "$KEEP"
cp "$NEW" "$APP/Contents/MacOS/openjk_sp.arm64.new"
SDL="$(otool -L "$NEW" | awk '/libSDL2/ {print $1; exit}')"
install_name_tool -change "$SDL" @executable_path/../Frameworks/libSDL2-2.0.0.dylib "$APP/Contents/MacOS/openjk_sp.arm64.new"
mv "$APP/Contents/MacOS/openjk_sp.arm64.new" "$APP/Contents/MacOS/openjk_sp.arm64"
# the renderer: light on bent bodies follows all bones
R=rdsp-vanilla_arm64.dylib; KEEP="$ROOT/code/$R.stock"; [[ -e "$KEEP" || ! -e "$APP/Contents/MacOS/$R" ]] || cp "$APP/Contents/MacOS/$R" "$KEEP"
cp "$(find "$SRC/build_engine" -type f -name $R | head -1)" "$APP/Contents/MacOS/$R.new"; codesign --force --sign - "$APP/Contents/MacOS/$R.new"; mv "$APP/Contents/MacOS/$R.new" "$APP/Contents/MacOS/$R"
codesign --force --deep --sign - "$APP"
