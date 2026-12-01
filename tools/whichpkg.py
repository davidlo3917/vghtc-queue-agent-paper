"""whichpkg.py <file>: print the TeX Live package whose runfiles contain <file> (reads $TEXSCRATCH/texlive.tlpdb)."""
import os, sys
want = "/" + sys.argv[1]
name = None
for line in open(os.path.join(os.environ["TEXSCRATCH"], "texlive.tlpdb"), encoding="utf-8", errors="replace"):
    if line.startswith("name "):
        name = line.split()[1]
    elif line.startswith(" ") and line.rstrip().endswith(want) and "/doc/" not in line and "/source/" not in line and "." not in name.replace("-", ""):
        print(name); break
