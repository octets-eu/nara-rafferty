#!/bin/zsh
# Packs the game as one app in a disk image. Nothing of the bought game is in it: only files that are in git, the maps we compiled, our menus and our game code.
# Usage: ./make_installer.sh [folder for the image]      first once ./build_sdl.sh
# With --maps folder: packs the compiled maps, for people who want to build the installer without the map compiler (they unpack it in game/base)
# With --parts folder: puts what the player has to bring into that folder (the four files, and dv_parade.pk3 with the figures made from them), only for our own Macs
set -e; set -o pipefail
HERE="${0:A:h}" ROOT="${0:A:h:h:h}" MIN=11.0
if [[ "$1" == --parts ]]; then
  mkdir -p "$2"; for i in 0 1 2 3; do cp -c "$ROOT/game/base/assets$i.pk3"(:A) "$2/assets$i.pk3" 2>/dev/null || cp -L "$ROOT/game/base/assets$i.pk3" "$2/assets$i.pk3"; done
  P="${2:A}/dv_parade.pk3"
  (cd "$ROOT/game/base" && comm -23 <(find models -type f -not -name .DS_Store | sort) <(git ls-files models | sort) | zip -q "$P.new" -@); mv "$P.new" "$P"; ls -la "$2"; exit
fi
MAPS=(village giants empire island demo payday2 village_end)
for m in $MAPS; do [[ -e "$ROOT/game/base/maps/$m.bsp" ]] || { echo "the map $m is not compiled: ./build.sh $m, or unpack only-for-developers-maps.zip in game/base"; exit 1; }; done
python3 "$HERE/check_maps.py" "$ROOT/game/base" $MAPS          # stops here if a map holds models of the bought game
if [[ "$1" == --maps ]]; then
  mkdir -p "$2"; P="${2:A}/only-for-developers-maps.zip"; cd "$ROOT/game/base"; F=(); for m in $MAPS; do F+=(maps/$m.bsp); [[ -e maps/$m.hide ]] && F+=(maps/$m.hide); done; zip -q "$P.new" $F; mv "$P.new" "$P"; ls -la "$P"; exit
fi
[[ -e "$HERE/sdl/libSDL3.dylib" ]] || { echo "first ./build_sdl.sh"; exit 1; }
OUT="${1:-$ROOT}" W="${$(mktemp -d):A}" ENGINE="$ROOT/game/openjk_sp.arm64.app/Contents"
A="$W/image/Nara Rafferty.app/Contents"; mkdir -p "$A/MacOS" "$A/Frameworks" "$A/Resources/base/maps" "$A/Resources/licences"
# --- our files
cd "$ROOT/game/base"
[[ -z "$(git status --porcelain .)" ]] || { echo "first commit, only what is in git gets into the app:"; git status --short .; exit 1; }
git ls-files -z . | tar --null -T - --exclude dvshot.cfg -cf - | tar xf - -C "$A/Resources/base"
[[ $(find "$A/Resources/base" -type f | wc -l) -eq $(( $(git ls-files . | wc -l) - 1 )) ]] || { echo "files are missing"; exit 1; }
for m in $MAPS; do cp maps/$m.bsp "$A/Resources/base/maps/"; [[ -e maps/$m.hide ]] && cp maps/$m.hide "$A/Resources/base/maps/"; done
cp jagamearm64.dylib z_dv_menus.pk3 "$A/Resources/base/"
if [[ -d sound/nara ]]; then rsync -a --exclude .DS_Store sound/nara "$A/Resources/base/sound/"; else echo "without her voice: it is not part of the open repository"; fi
# --- engine, launcher
cp "$ENGINE/MacOS/openjk_sp.arm64" "$ENGINE/MacOS/rdsp-vanilla_arm64.dylib" "$A/MacOS/"
cp "$HERE"/sdl/*.dylib "$A/Frameworks/"
swiftc -O -target arm64-apple-macos$MIN -o "$A/MacOS/Nara Rafferty" "$HERE/launcher.swift"
clang -arch arm64 -mmacosx-version-min=$MIN -dynamiclib -undefined dynamic_lookup -o "$A/MacOS/hidpi.dylib" "$ROOT/tools/hidpi.c"
"$ROOT/tools/venv/bin/python" "$HERE/make_icon.py" "$A/Resources/nara.icns"
cp "$HERE/first.cfg" "$A/Resources/"
cp "$ROOT/code/OpenJK/LICENSE.txt" "$A/Resources/licences/OpenJK-GPL2.txt"; cp "$ROOT/code/openjk.patch" "$A/Resources/licences/our-changes-to-OpenJK.patch"; git -C "$ROOT/code/OpenJK" rev-parse HEAD > "$A/Resources/licences/OpenJK-version.txt"; cp "$HERE/sdl/LICENSE-SDL.txt" "$ROOT/LICENSE" "$ROOT/LICENSE-ART.md" "$A/Resources/licences/"; cp "$ROOT"/tools/ui/fonts/*.txt "$A/Resources/licences/" 2>/dev/null || true
VERSION=0.1.1 DEBUG=true          # DEBUG: page "Workshop" in the book and pictures per second without -debug; false when we are ready
cat > "$A/Info.plist" <<E
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleExecutable</key><string>Nara Rafferty</string>
<key>CFBundleIdentifier</key><string>eu.octets.nara-rafferty</string>
<key>CFBundleName</key><string>Nara Rafferty</string>
<key>CFBundleDisplayName</key><string>Nara Rafferty</string>
<key>CFBundleIconFile</key><string>nara.icns</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleShortVersionString</key><string>$VERSION</string>
<key>CFBundleVersion</key><string>$VERSION</string>
<key>LSMinimumSystemVersion</key><string>$MIN</string>
<key>LSApplicationCategoryType</key><string>public.app-category.action-games</string>
<key>LSSupportsGameMode</key><true/>
<key>NSHighResolutionCapable</key><true/>
<key>NaraDebug</key><$DEBUG/>
</dict></plist>
E
# --- nothing of the bought game may be inside
(cd "$A/Resources/base"; find models textures gfx -type f) | while read -r f; do git -C "$ROOT/game/base" ls-files --error-unmatch "$f" > /dev/null; done
[[ -z "$(find "$A" -name 'assets*.pk3' -o -name dv_parade.pk3)" ]]
for f in "$A"/MacOS/* "$A"/Frameworks/*.dylib "$A/Resources/base/jagamearm64.dylib"; do
  echo "${f:t}: macOS $(vtool -show-build "$f" | awk '/minos/ {print $2; exit}')"; codesign --force --sign - "$f"
done
codesign --force --sign - "$W/image/Nara Rafferty.app"; codesign --verify --deep --strict "$W/image/Nara Rafferty.app"
cp "$HERE/README.txt" "$W/image/Read me first.txt"; ln -s /Applications "$W/image/Applications"
hdiutil create -quiet -ov -volname "Nara Rafferty" -srcfolder "$W/image" -format ULMO "$W/Nara Rafferty.dmg"
mkdir -p "$OUT"; cp "$W/Nara Rafferty.dmg" "$OUT/Nara Rafferty.dmg.new"; mv "$OUT/Nara Rafferty.dmg.new" "$OUT/Nara Rafferty.dmg"
du -sh "$W/image/Nara Rafferty.app" "$OUT/Nara Rafferty.dmg"; echo "app for tests: $W/image"
