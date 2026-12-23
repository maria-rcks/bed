#!/bin/bash
# run.sh [SECONDS] : every comparison of out/sed with GNU sed 4.9 in /usr/bin/sed. Needs Python 3 and
# strace, about 4 GB in /dev/shm, and the locales C.UTF-8 and en_US.UTF-8.
cd "$(dirname "$0")/.." || exit 2; s=${1:-30} n=$PWD/out/sed bad=0; ulimit -c 0
[ -x "$n" ] || { echo "run ./build first"; exit 2; }
/usr/bin/sed --version | head -1 | grep -q '4\.9' || echo "note: /usr/bin/sed is not GNU sed 4.9, so differences may be the version's"
for t in "sed_fuzz.py $n $s 4" "sed_chunks.py /usr/bin/sed $n $s 4" "sed_flow.py /usr/bin/sed $n" "sed_over.py /usr/bin/sed $n" "sed_edit.py /usr/bin/sed $n $s" "sed_wrong.py /usr/bin/sed $n $s 4" "sed_files.py /usr/bin/sed $n" "sed_set.py /usr/bin/sed $n"; do
  echo "== ${t%% *}"; python3 test/$t || bad=1
done
echo "== sed_reuse.sh"; bash test/sed_reuse.sh /usr/bin/sed "$n" || bad=1
if command -v clang > /dev/null; then
  echo "== alloc_test.c"; clang -O2 -mavx2 -fno-builtin alloc.c mem.c test/alloc_test.c -o out/alloc_test && out/alloc_test || bad=1
fi
exit $bad
