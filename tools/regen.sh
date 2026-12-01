#!/bin/sh
# regen.sh: rebuild all six PDFs of this project on this machine and copy them next to their sources.
#   TEXSCRATCH=<scratch dir> sh tools/regen.sh
# Downloads (TeX Live 2023 packages, Noto CJK TC fonts, package index) and build files go to $TEXSCRATCH,
# nothing is installed. It does NOT regenerate engproc/main*.tex; for that run first:
#   python3 tools/to_engproc.py . engproc        (overwrites engproc/main.tex and engproc/main_zhtw.tex)
# Local limits: no Ghostscript, so the two MDPI logos are blank stand-ins (Overleaf renders the real ones).
P=$(cd "$(dirname "$0")/.." && pwd); TOOLS=$P/tools
S=${TEXSCRATCH:?set TEXSCRATCH to a scratch directory}; export TEXSCRATCH=$S PATH=/Library/TeX/texbin:$PATH
T=$S/texmf; B=$S/build; mkdir -p "$T" "$S/tlpkg" "$S/fonts"; export TEXMFHOME="{$T,$HOME/Library/texmf}"
[ -s "$S/texlive.tlpdb" ] || { curl -fsSL --max-time 300 -o "$S/texlive.tlpdb.xz" https://mirrors.mit.edu/CTAN/systems/texlive/tlnet/tlpkg/texlive.tlpdb.xz && xz -d "$S/texlive.tlpdb.xz"; } || { echo "cannot download the package index"; exit 1; }
for u in Serif/OTF/TraditionalChinese/NotoSerifCJKtc-Regular.otf Serif/OTF/TraditionalChinese/NotoSerifCJKtc-Bold.otf Sans/OTF/TraditionalChinese/NotoSansCJKtc-Regular.otf; do
  [ -s "$S/fonts/$(basename $u)" ] || curl -fsSL --max-time 300 -o "$S/fonts/$(basename $u)" "https://github.com/notofonts/noto-cjk/raw/main/$u" || { echo "cannot download $u"; exit 1; }
done
rm -rf "$B"; mkdir -p "$B"; cd "$B" || exit 1; ln -s "$S/fonts" fonts; cp -R "$P/engproc/Definitions" Definitions
# blank stand-ins for the two EPS logos, and a class copy that uses them (XeLaTeX cannot read EPS here at all)
mk() { printf '\\documentclass{article}\\usepackage[paperwidth=%sbp,paperheight=%sbp,margin=0pt]{geometry}\\pagestyle{empty}\\begin{document}\\null\\end{document}\n' "$2" "$3" > ph.tex; pdflatex -interaction=batchmode ph.tex >/dev/null 2>&1; mv ph.pdf "Definitions/$1-eps-converted-to.pdf"; }
mk logo-mdpi 74 49; mk logo-updates 100 36
cp -R Definitions zhdefs; sed -i '' 's#Definitions/logo-mdpi\.eps#zhdefs/logo-mdpi-eps-converted-to.pdf#g; s#Definitions/logo-updates}#zhdefs/logo-updates-eps-converted-to.pdf}#g' zhdefs/mdpi.cls
fail=0
one() { # one <engine> <job> <source> <target pdf> [classdir]
  if [ "$1" = xelatex ]; then python3 "$TOOLS/localcopy.py" "$3" "$2.tex" $5 || { fail=1; return; }; else cp "$3" "$2.tex"; fi
  for i in 1 2 3; do sh "$TOOLS/build.sh" "$1" "$2.tex" || { fail=1; echo "FAILED  $4"; return; }; done
  u=$(pdftotext "$2.pdf" - 2>/dev/null | grep -c '??'); t=$(pdftotext "$2.pdf" - 2>/dev/null | grep -c 'TODO')
  echo "ok  $(pdfinfo "$2.pdf" | awk '/Pages/{print $2}') pages  overfull=$(grep -c '^Overfull' "$2.log") missing-glyphs=$(grep -c 'Missing character' "$2.log") unresolved=$u todo-lines=$t  $4"
  cp "$2.pdf" "$4"
}
one xelatex  ieee_en "$P/main.tex"                           "$P/main.pdf"
one xelatex  ieee_zh "$P/main_zhtw.tex"                      "$P/main_zhtw.pdf"
one pdflatex eng_en  "$P/engproc/main.tex"                   "$P/engproc/main.pdf"
one xelatex  eng_zh  "$P/engproc/main_zhtw.tex"              "$P/engproc/main_zhtw.pdf" zhdefs
one pdflatex abs_en  "$P/engproc/abstract_ICEIB2027.tex"      "$P/engproc/abstract_ICEIB2027.pdf"
one xelatex  abs_zh  "$P/engproc/abstract_ICEIB2027_zhtw.tex" "$P/engproc/abstract_ICEIB2027_zhtw.pdf" zhdefs
exit $fail
