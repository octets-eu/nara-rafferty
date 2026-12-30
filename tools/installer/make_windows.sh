#!/bin/zsh
# Builds the Windows version on the Mac and packs it as a zip file. Nothing of the bought game is in it: only files that are in git, the maps we compiled, our menus, engine and game code.
# Usage: ./make_windows.sh [folder for the zip]
# The compiler (llvm-mingw, 64 bit) is fetched once into win/toolchain. A second build goes to code/OpenJK/build_win, the Mac version is not touched.
set -e; set -o pipefail
VERSION=0.3-trial DEBUG=true          # DEBUG as in make_installer.sh
HERE="${0:A:h}" ROOT="${0:A:h:h:h}"; SRC="$ROOT/code/OpenJK" B="$ROOT/code/OpenJK/build_win" T="$HERE/win/toolchain" OUT="${1:-$ROOT}"
MAPS=(village giants empire island demo payday2 village_end)
for m in $MAPS; do [[ -e "$ROOT/game/base/maps/$m.bsp" ]] || { echo "the map $m is not compiled"; exit 1; }; done
python3 "$HERE/check_maps.py" "$ROOT/game/base" $MAPS
if [[ ! -x "$T/bin/x86_64-w64-mingw32-clang++" ]]; then
  Z="$(mktemp -d)/t.tar.xz"; curl -fL -o "$Z" https://github.com/mstorsjo/llvm-mingw/releases/download/20261215/llvm-mingw-20261215-ucrt-macos-universal.tar.xz
  echo "b4351e7d29b9b0a706802a29e9006b0c617e06608d8d781d521d463c783bf46c  $Z" | shasum -a 256 -c -; mkdir -p "$T"; tar xJf "$Z" -C "$T" --strip-components 1
fi
W="${$(mktemp -d):A}"; A="$W/Nara Rafferty"; mkdir -p "$A/base/maps" "$A/licences" "$B"
# --- icon, names, manifest: the same for engine and launcher
"$ROOT/tools/venv/bin/python" -c "import sys; from PIL import Image; Image.open(sys.argv[1]).convert('RGBA').crop((100, 100, 924, 924)).resize((256, 256), Image.LANCZOS).save(sys.argv[2], sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])" "$HERE/icon.png" "$B/nara.ico"
cp "$HERE/win/nara.manifest" "$B/"
cat > "$B/nara_win.rc" <<E
#include <windows.h>
1 ICON "$B/nara.ico"
1 24 "$B/nara.manifest"
1 VERSIONINFO
FILEVERSION 0,3,0,0
PRODUCTVERSION 0,3,0,0
BEGIN
  BLOCK "StringFileInfo"
  BEGIN
    BLOCK "040904b0"
    BEGIN
      VALUE "CompanyName", "octets.eu"
      VALUE "FileDescription", "Nara Rafferty"
      VALUE "FileVersion", "$VERSION"
      VALUE "ProductName", "Nara Rafferty Topples the Empire"
      VALUE "ProductVersion", "$VERSION"
      VALUE "LegalCopyright", "Unofficial fan project. Engine: OpenJK, GPL 2"
    END
  END
  BLOCK "VarFileInfo"
  BEGIN
    VALUE "Translation", 0x409, 1200
  END
END
E
# --- engine, renderer, game
cat > "$B/toolchain.cmake" <<E
set(CMAKE_SYSTEM_NAME Windows)
set(CMAKE_SYSTEM_PROCESSOR AMD64)
set(CMAKE_C_COMPILER "$T/bin/x86_64-w64-mingw32-clang")
set(CMAKE_CXX_COMPILER "$T/bin/x86_64-w64-mingw32-clang++")
set(CMAKE_RC_COMPILER "$T/bin/x86_64-w64-mingw32-windres")
set(CMAKE_FIND_ROOT_PATH "$T/x86_64-w64-mingw32")
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE ONLY)
E
OFF=(); for t in MPEngine MPGame MPCGame MPUI MPDed MPRdVanilla MPRend2 JK2SPEngine JK2SPGame JK2SPRdVanilla; do OFF+=(-DBuild$t=OFF); done
LOG="$B/build.log"
{ cmake -S "$SRC" -B "$B" -DCMAKE_TOOLCHAIN_FILE="$B/toolchain.cmake" -DCMAKE_BUILD_TYPE=Release -DCMAKE_RC_FLAGS="-DNARA_WINDOWS -I\"$B\"" -DCMAKE_EXE_LINKER_FLAGS="-static -s" -DCMAKE_SHARED_LINKER_FLAGS="-static -s" -DBuildSPEngine=ON -DBuildSPGame=ON -DBuildSPRdVanilla=ON $OFF && cmake --build "$B" -j 12; } > "$LOG" 2>&1 || { grep -E "error|Error" "$LOG" | head -20; echo "see $LOG"; exit 1; }
cp "$B/openjk_sp.x86_64.exe" "$B/rdsp-vanilla_x86_64.dll" "$B/jagamex86_64.dll" "$SRC/lib/SDL2/bin/x64/SDL2.dll" "$A/"
# --- launcher
"$T/bin/x86_64-w64-mingw32-windres" -I "$B" "$B/nara_win.rc" "$B/nara_win.o"
"$T/bin/x86_64-w64-mingw32-clang++" -std=c++17 -O2 -municode -mwindows -static -s -DUNICODE -D_UNICODE -DNARA_VERSION="L\"$VERSION\"" -DNARA_DEBUG=$DEBUG -Wno-misleading-indentation -o "$A/Nara Rafferty.exe" "$HERE/win/launcher.cpp" "$HERE/win/parade.cpp" "$B/nara_win.o" -lole32 -luuid -lshell32 -ladvapi32
# --- our files
cd "$ROOT/game/base"
[[ -z "$(git status --porcelain .)" ]] || { echo "first commit, only what is in git gets into the package:"; git status --short .; exit 1; }
git ls-files -z . | tar --null -T - --exclude dvshot.cfg -cf - | tar xf - -C "$A/base"
[[ $(find "$A/base" -type f | wc -l) -eq $(( $(git ls-files . | wc -l) - 1 )) ]] || { echo "files are missing"; exit 1; }
for m in $MAPS; do cp maps/$m.bsp "$A/base/maps/"; [[ -e maps/$m.hide ]] && cp maps/$m.hide "$A/base/maps/"; done
cp z_dv_menus.pk3 "$A/base/"
if [[ -d sound/nara ]]; then rsync -a --exclude .DS_Store sound/nara "$A/base/sound/"; else echo "without her voice: it is not part of the open repository"; fi
cp "$HERE/first.cfg" "$A/"; sed 's/$/\r/' "$HERE/README-windows.txt" > "$A/Read me first.txt"
cp "$SRC/LICENSE.txt" "$A/licences/OpenJK-GPL2.txt"; cp "$ROOT/code/openjk.patch" "$A/licences/our-changes-to-OpenJK.patch"; git -C "$SRC" rev-parse HEAD > "$A/licences/OpenJK-version.txt"; cp "$HERE/sdl/LICENSE-SDL.txt" "$ROOT/LICENSE" "$ROOT/LICENSE-ART.md" "$A/licences/"; cp "$ROOT"/tools/ui/fonts/*.txt "$A/licences/" 2>/dev/null || true
# --- nothing of the bought game, nothing for the Mac
(cd "$A/base"; find models textures gfx -type f) | while read -r f; do git -C "$ROOT/game/base" ls-files --error-unmatch "$f" > /dev/null; done
[[ -z "$(find "$A" -name 'assets*.pk3' -o -name dv_parade.pk3 -o -name '*.dylib' -o -name .DS_Store)" ]]
mkdir -p "$OUT"; Z="${OUT:A}/Nara-Rafferty-$VERSION-windows.zip"; (cd "$W"; zip -q -r -9 "$W/n.zip" "Nara Rafferty"); mv "$W/n.zip" "$Z"
du -sh "$A" "$Z"; echo "folder for tests: $A"
