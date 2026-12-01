#!/bin/sh
# fetch.sh <pkg>: download one TeX Live 2023 package into $TEXSCRATCH/texmf.
# The 2023 archive is deliberate: the local install is BasicTeX 2023 and current CTAN packages need a newer LaTeX kernel.
S=${TEXSCRATCH:?}; T=$S/texmf; p=$1
[ -d "$S/tlpkg/$p" ] && exit 2
for m in https://ftp.math.utah.edu/pub/tex/historic/systems/texlive/2023/tlnet-final https://ftp.tu-chemnitz.de/pub/tug/historic/systems/texlive/2023/tlnet-final; do
  if curl -fsSL --max-time 120 -o "$S/tlpkg/$p.tar.xz" "$m/archive/$p.tar.xz" 2>/dev/null; then
    mkdir -p "$S/tlpkg/$p" && tar -xJf "$S/tlpkg/$p.tar.xz" -C "$S/tlpkg/$p" && for d in tex fonts; do [ -d "$S/tlpkg/$p/$d" ] && cp -R "$S/tlpkg/$p/$d" "$T/"; done
    exit 0
  fi
done
exit 1
