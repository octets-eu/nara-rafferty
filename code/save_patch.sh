#!/bin/zsh
# Writes our changes to OpenJK, new files included, to code/openjk.patch. Does not touch the clone or its index.
# Restore: git clone https://github.com/JACoders/OpenJK.git, git checkout <first line of the patch>, git apply ../openjk.patch
set -e
HERE="${0:A:h}"
cd "$HERE/OpenJK"
TMP="$(mktemp -d)"
cp .git/index "$TMP/index"
export GIT_INDEX_FILE="$TMP/index"
git add -A code shared
{ echo "OpenJK $(git rev-parse HEAD)"; echo; git diff --cached --binary --full-index HEAD; } > "$HERE/openjk.patch"
