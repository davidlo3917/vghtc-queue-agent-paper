"""localcopy.py <src.tex> <out.tex> [classdir]: make a local-build copy of a source file.
XeTeX on this Mac cannot find the fonts by family name, so the copy loads the same fonts by file
(TeX Gyre from ~/Library/texmf, Noto CJK TC from ./fonts/). With classdir, the MDPI class is taken
from that folder (a copy patched to use the stand-in logo PDFs). The project sources are never changed."""
import sys
src, out = sys.argv[1], sys.argv[2]
g = "[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic]"
s = open(src, encoding="utf-8").read()
subs = [(f"\\set{k}font{{TeX Gyre {n}}}", f"\\set{k}font{{texgyre{n.lower()}}}" + g)
        for k, n in (("main", "Termes"), ("sans", "Heros"), ("mono", "Cursor"), ("main", "Pagella"))]
subs += [("\\setCJKmainfont{Noto Serif CJK TC}[ItalicFont=Noto Serif CJK TC, BoldFont=Noto Serif CJK TC Bold, BoldItalicFont=Noto Serif CJK TC Bold, SlantedFont=Noto Serif CJK TC, SmallCapsFont=Noto Serif CJK TC]",
          "\\setCJKmainfont{NotoSerifCJKtc-Regular.otf}[Path=fonts/, ItalicFont=NotoSerifCJKtc-Regular.otf, BoldFont=NotoSerifCJKtc-Bold.otf, BoldItalicFont=NotoSerifCJKtc-Bold.otf, SlantedFont=NotoSerifCJKtc-Regular.otf, SmallCapsFont=NotoSerifCJKtc-Regular.otf]"),
         ("\\setCJKsansfont{Noto Sans CJK TC}", "\\setCJKsansfont{NotoSansCJKtc-Regular.otf}[Path=fonts/]"),
         ("\\setCJKmonofont{Noto Sans CJK TC}", "\\setCJKmonofont{NotoSansCJKtc-Regular.otf}[Path=fonts/]")]
if len(sys.argv) > 3:
    subs.append(("{Definitions/mdpi}", "{" + sys.argv[3] + "/mdpi}"))
for a, b in subs:
    s = s.replace(a, b)
assert "{Noto S" not in s and "{TeX Gyre" not in s, "a font line was not rewritten; check the \\set...font lines in " + src
open(out, "w", encoding="utf-8").write(s)
