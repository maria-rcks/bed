#!/bin/bash
# sed_reuse.sh OLD NEW : patterns that an empty s// takes again, on text with characters past ASCII, where GNU
# steps through a character byte by byte after an empty match.
OLD=$1 NEW=$2; export LC_ALL=C.UTF-8; n=0; d=0; RANDOM=7
P=('a*' '[ab]*' '[a\]*' 'b*a*' '[^x]*' '\w*' 'x*$' '^a*' '[a-c]*' '\(ab\)*' 'é*' '.*' 'a' 'é' '[[:space:]]*' 'a\?')
for p in "${P[@]}"; do for q in "/$p/s//X/g" "/$p/Ms//X/g" "/$p/s//X/2" "s/$p/Y/;s//X/g" "/b/s//X/g;/$p/s//Z/g" "/$p/,/b/s//X/2g" "s//X/g;/$p/p" "/$p/{s//X/g;s/b/c/;s//Q/3}" "/$p/s//[&]/g" "/$p/I s//X/g"; do for t in 'bé^' 'abé日本a' 'é' '' $'a\xe9b' 'xaaéx aé'; do for f in "" -n; do
a=$(printf '%s\n%s\nb\n' "$t" "$t" | (exec -a sed "$OLD" $f "$q") 2>&1 | od -c; echo ${PIPESTATUS[1]}); b=$(printf '%s\n%s\nb\n' "$t" "$t" | (exec -a sed "$NEW" $f "$q") 2>&1 | od -c; echo ${PIPESTATUS[1]}); n=$((n+1)); [ "$a" = "$b" ] || { d=$((d+1)); [ $d -lt 6 ] && echo "DIFF $q on $t"; }; done; done; done; done; echo "reused patterns $n different $d"; [ $d = 0 ]
