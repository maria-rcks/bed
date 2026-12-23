#!/bin/bash
# gnu_suite.sh [FOLDER] : fetches GNU sed 4.9, builds it, and runs its own test suite twice, with GNU's
# sed and with out/sed. Nothing of it is kept in this repository. Needs a C compiler, make and perl;
# valgrind for two of the tests, which report false errors for any static program.
set -euo pipefail
n=$(cd "$(dirname "$0")/.." && pwd)/out/sed; w=${1:-$(mktemp -d)}; cd "$w"
curl -fsSL https://ftp.gnu.org/gnu/sed/sed-4.9.tar.xz | tar -xJ
cd sed-4.9 && ./configure -q > configure.out 2>&1 && make -j8 > make.out 2>&1 && cd ..
rm -rf ours && cp -a sed-4.9 ours && cp "$n" ours/sed/sed && touch -d '+1 hour' ours/sed/sed
for k in sed-4.9 ours; do
  (cd $k; BLOOD_SED_ORIGINAL="$w/sed-4.9/sed/sed" make -j8 check $([ $k = ours ] && echo "-o sed/sed") > check.out 2>&1 || true
   echo "$k: $(grep -aE '^# (TOTAL|PASS|SKIP|FAIL|ERROR)' check.out | head -5 | tr '\n' ' ')"; grep -aE '^(FAIL|ERROR):' check.out || true)
done
cmp -s "$n" ours/sed/sed && echo "the second line is out/sed" || { echo "make replaced out/sed: no result"; exit 1; }
