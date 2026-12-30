#!/bin/zsh
# Builds SDL3 and sdl2-compat (window, keyboard, mouse, sound) for macOS 11 and newer: the libraries from Homebrew only run on the macOS they were made for
# Result: tools/installer/sdl/*.dylib (not in git), dev holds the headers. Usage: ./build_sdl.sh [folder for the work]
set -e
HERE="${0:A:h}" WORK="${1:-$(mktemp -d)}" MIN=11.0
mkdir -p "$WORK/src3" "$WORK/src2" "$HERE/sdl/dev"
get() { curl -sSfL -o "$1" "$2"; echo "$3  $1" | shasum -a 256 -c - }
get "$WORK/sdl3.tgz" https://github.com/libsdl-org/SDL/releases/download/release-3.4.18/SDL3-3.4.18.tar.gz 9c75cf16330322c217dedd2e0609f1124f1b54b8633e763467b4684d0f4334a3
get "$WORK/sdl2.tgz" https://github.com/libsdl-org/sdl2-compat/releases/download/release-2.32.74/sdl2-compat-2.32.74.tar.gz ec68abde77e2e459c8abc4f9587b8976b5d2a657b2bfda2fb3a079b0f8924588
tar xzf "$WORK/sdl3.tgz" -C "$WORK/src3" --strip-components 1; tar xzf "$WORK/sdl2.tgz" -C "$WORK/src2" --strip-components 1
C=(-DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET=$MIN)
cmake -S "$WORK/src3" -B "$WORK/b3" $C -DSDL_SHARED=ON -DSDL_STATIC=OFF -DSDL_TEST_LIBRARY=OFF -DSDL_TESTS=OFF -DSDL_EXAMPLES=OFF -DCMAKE_INSTALL_PREFIX="$WORK/i3" > "$WORK/log3"
cmake --build "$WORK/b3" -j 12 --target install >> "$WORK/log3" 2>&1
cmake -S "$WORK/src2" -B "$WORK/b2" $C -DSDL2COMPAT_TESTS=OFF -DSDL2COMPAT_STATIC=OFF -DCMAKE_PREFIX_PATH="$WORK/i3" -DCMAKE_INSTALL_PREFIX="$WORK/i2" > "$WORK/log2"
cmake --build "$WORK/b2" -j 12 --target install >> "$WORK/log2" 2>&1
cp -L "$WORK/i3/lib/libSDL3.dylib" "$HERE/sdl/libSDL3.dylib"; cp -L "$WORK/i2/lib/libSDL2-2.0.0.dylib" "$HERE/sdl/libSDL2-2.0.0.dylib" 2>/dev/null || cp -L "$WORK/i2/lib/libSDL2.dylib" "$HERE/sdl/libSDL2-2.0.0.dylib"
install_name_tool -id @executable_path/../Frameworks/libSDL3.dylib "$HERE/sdl/libSDL3.dylib"; install_name_tool -id @executable_path/../Frameworks/libSDL2-2.0.0.dylib "$HERE/sdl/libSDL2-2.0.0.dylib"
cp -R "$WORK"/i2/* "$HERE/sdl/dev/"          # headers, build_engine.sh uses them
cp "$WORK/src3/LICENSE.txt" "$HERE/sdl/LICENSE-SDL.txt"
for f in "$HERE"/sdl/*.dylib; do codesign --force --sign - "$f"; echo "${f:t} $(vtool -show-build "$f" | awk '/minos/ {print "macOS " $2}')"; otool -L "$f" | grep -E 'homebrew|/Users/' || true; done
