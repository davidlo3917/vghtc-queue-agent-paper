#!/bin/sh
# build.sh <pdflatex|xelatex> <file.tex>: compile once; whenever a package or font is missing, fetch it and try again.
S=${TEXSCRATCH:?}; T=$S/texmf; HERE=$(cd "$(dirname "$0")" && pwd)
eng=$1; f=$2; j=${f%.tex}
for i in $(seq 1 90); do
  maps=""; [ "$eng" = pdflatex ] && for m in $(find $T/fonts/map -name "*.map" 2>/dev/null | xargs -n1 basename 2>/dev/null | sort -u); do maps="$maps\\pdfmapfile{+$m}"; done
  $eng -interaction=nonstopmode -halt-on-error "$maps\\input{$f}" > "$j.stdout" 2>&1
  rc=$?
  miss=$(grep -oE "File \`[^']+' not found" "$j.log" | head -1 | sed -E "s/File \`([^']+)' not found/\1/")
  [ -z "$miss" ] && miss=$(grep -oE "=[a-z0-9-]+ at [0-9.]+pt not loadable" "$j.log" | head -1 | sed -E 's/=([a-z0-9-]+) at.*/\1.tfm/')
  [ -z "$miss" ] && miss=$(grep -ohE "mktexpk: don't know how to create bitmap font for [a-z0-9-]+" "$j.log" "$j.stdout" | head -1 | awk '{print $NF".pfb"}')
  if [ -z "$miss" ]; then
    [ $rc -eq 0 ] && exit 0
    echo "STOP ($f): real LaTeX error"; grep -E "^!" -A5 "$j.log" | head -16; exit 1
  fi
  pk=$(python3 "$HERE/whichpkg.py" "$miss")
  [ -z "$pk" ] && { echo "NO PACKAGE for $miss ($f)"; grep -E "^!" -A5 "$j.log" | head -8; exit 1; }
  "$HERE/fetch.sh" "$pk" || { echo "CANNOT FETCH $pk for $miss ($f)"; exit 1; }
done
