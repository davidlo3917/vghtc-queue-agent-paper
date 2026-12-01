# Queue Agent paper (ICEIB 2027)

**Quantile-Based Departure Time Recommendation for Outpatients Using Publicly Available Hospital Queue Display Data**

Paper sources and PDFs for the Queue Agent study: a patient-side agent that reads a hospital's public queue display and tells an outpatient when to leave home. The data collector, analysis code and results are in [vghtc-queue-agent](https://github.com/davidlo3917/vghtc-queue-agent); every number in the paper comes from there.

Target venue: [ICEIB 2027](https://www.iceib.asia), Tamkang University, New Taipei, 23–25 April 2027. Abstract due 1 March 2027; full paper (4–8 pages, English only) due 20 April 2027.

## Files

| File | What it is | Edit it? |
|---|---|---|
| `main.tex` | English paper, IEEE two-column (6 pages) | Yes: source of truth for the English text |
| `main_zhtw.tex` | Traditional Chinese paper, IEEE format (6 pages). Longer than the English one: it keeps a flowchart, a stability table, extra result paragraphs and one more reference | Yes: source of truth for the Chinese text |
| `engproc/main.tex`, `engproc/main_zhtw.tex` | The same two papers in the MDPI *Engineering Proceedings* format the conference uses | **No**: generated, see below |
| `engproc/abstract_ICEIB2027.tex` | Two-page English extended abstract, MDPI format | Yes |
| `engproc/abstract_ICEIB2027_zhtw.tex` | Chinese version of the abstract, for internal use | Yes |
| `engproc/abstract_ICEIB2027.txt` | Paste-ready title, authors, keywords, and the short (127-word) and full (262-word) abstracts for the submission form | Yes, keep in step with the `.tex` files |
| `engproc/Definitions/` | MDPI's official LaTeX class, unmodified | No |
| `Engineering_proceedings_Template.docx` | The conference's Word template, kept as the format reference | No |
| `tools/` | Conversion and build scripts | |

Each `.tex` has a built `.pdf` of the same name beside it.

## Changing the paper

1. Edit `main.tex` and/or `main_zhtw.tex`.
2. Regenerate the MDPI versions:

   ```sh
   python3 tools/to_engproc.py . engproc
   ```

   This overwrites `engproc/main.tex` and `engproc/main_zhtw.tex`. The body text is carried over unchanged; only the wrapper, floats, cross-reference wording, date style, captions and reference list change format. Format changes belong in `tools/to_engproc.py`, not in the generated files.
3. If a number changed, update the two extended abstracts and the `.txt` by hand. They are not generated.
4. Rebuild the PDFs.

## Building the PDFs

**Overleaf or a full TeX Live:** compile each file directly. The IEEE files and every Chinese file need XeLaTeX (the Chinese ones use Noto Serif/Sans CJK TC); `engproc/main.tex` and the English abstract use pdfLaTeX. The `engproc` files need the `Definitions/` folder next to them.

**The Mac this was written on (BasicTeX 2023):**

```sh
TEXSCRATCH=/path/to/a/scratch/dir sh tools/regen.sh
```

This builds all six PDFs, copies each next to its source, and prints one line per file with pages, overfull boxes, missing glyphs, unresolved references and TODO lines. Nothing is installed: missing TeX Live 2023 packages, the Noto CJK fonts and all build files go to `$TEXSCRATCH`. The first run downloads about 100 MB and takes several minutes; later runs with the same directory are fast.

Local builds show blank boxes for the two MDPI logos because Ghostscript is not installed. Overleaf renders the real ones.

| Script | Purpose |
|---|---|
| `tools/to_engproc.py` | IEEE sources → MDPI sources |
| `tools/regen.sh` | Build all six PDFs |
| `tools/build.sh` | Compile one file, fetching any missing package and retrying |
| `tools/fetch.sh` | Download one package from the TeX Live 2023 archive |
| `tools/whichpkg.py` | Find which TeX Live package provides a file |
| `tools/localcopy.py` | Make a build copy that loads fonts by file name (sources are never modified) |

## Intended differences between versions

- **Chinese vs English paper:** the Chinese one is longer (see the table above); where both have a passage they say the same thing.
- **MDPI vs IEEE paper:** the abstract is shortened to 127 words, and the MDPI version adds back matter and an abbreviations list. Body text is otherwise identical.
- **Extended abstracts vs paper:** the model-versus-threshold comparison is quoted as "6–13 min shorter at an equal 10% miss rate" (interpolated), where the paper's abstract and conclusion quote "8–18 min … nearest a 5% miss rate". Both figures are in the paper's Results. The abstracts have no reference list or back matter.

## Open items (as of 1 December 2026)

- `engproc/main.pdf` is 10 pages; the limit is 8.
- The red `[TODO: …]` items in `engproc/main*.pdf` are the authors' declarations (contributions, funding, review board, consent, data availability, generative-AI disclosure, conflicts of interest) and two web access dates.
- Reference details still to verify: the 20.79% population figure against the primary table, Chocron *et al.* volume and pages, Shin *et al.* pages, and the wording of the Pak *et al.* result ("large underpredicted waits").
