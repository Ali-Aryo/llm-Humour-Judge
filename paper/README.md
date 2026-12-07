# Paper
IEEE conference format (`IEEEtran` V1.8b, the same class as Overleaf's IEEE Conference Template, included here so it builds anywhere).

## Build
```bash
cd paper
latexmk          # -> build/main.pdf
latexmk -c       # clean aux files
```
Needs a TeX install (MacTeX / TeX Live / MiKTeX). VS Code + LaTeX Workshop gives live preview.

## Layout
```
main.tex          # title, authors, abstract, packages; \input's the sections
sections/         # one file per section: 01_introduction, 02_related_work, 03_method, 04_results,
                  # 05_further_research, 06_conclusion, 07_appendix, 08_author_contributions
refs.bib          # references (entries marked VERIFY still need checking)
IEEEtran.cls/.bst # IEEE class + bibliography style
```
Figures are read straight from `../data/analysis/` (PDF versions), so re-running `analyze_results.py` updates the paper.

## Working together
- One sentence per line: git merges line by line, so two people can edit the same paragraph.
- Mostly work in different section files; pull before you start, push when you stop.
- `\todo{...}` shows red in the PDF; remove all before submitting.
