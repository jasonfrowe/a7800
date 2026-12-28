#!/bin/sh
# Collect what the emulator needs to run into a folder.
#     scripts/ci/package.sh FOLDER
set -e
cd "$(dirname "$0")/../.."
out=$1
mkdir -p "$out/hash"
if [ -f mame64.exe ]; then cp mame64.exe "$out/"; else cp mame64 "$out/"; fi
cp LICENSE.md README.md "$out/"
cp hash/a7800.xml "$out/hash/"   # the High Score Cart's: -cart hiscore
cp -R plugins ini artwork "$out/"
cp scripts/ci/README-prebuilt.txt "$out/README-prebuilt.txt"

# A Mac has no SDL2 of its own: put the one it was built with beside it.
if [ "$(uname)" = Darwin ]; then
  lib=$(otool -L "$out/mame64" | awk '/libSDL2/ {print $1}')
  case $lib in @rpath/*) lib=$(sdl2-config --prefix)/lib/${lib#@rpath/} ;; esac
  name=$(basename "$lib")
  cp "$lib" "$out/$name"
  chmod u+w "$out/$name"
  install_name_tool -id "@loader_path/$name" "$out/$name"
  install_name_tool -change "$(otool -L "$out/mame64" | awk '/libSDL2/ {print $1}')" \
    "@loader_path/$name" "$out/mame64"
  codesign -f -s - "$out/$name" "$out/mame64"
fi
