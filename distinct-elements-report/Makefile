MAIN := main
FINAL := final
BUILD := build
LATEXMK := latexmk
LATEXMK_FLAGS := -pdf -interaction=nonstopmode -halt-on-error -file-line-error -outdir=$(BUILD)

.PHONY: pdf draft final watch doctor clean

pdf draft:
	$(LATEXMK) $(LATEXMK_FLAGS) $(MAIN).tex

final:
	$(LATEXMK) $(LATEXMK_FLAGS) $(FINAL).tex

watch:
	$(LATEXMK) -pvc $(LATEXMK_FLAGS) $(MAIN).tex

doctor:
	@command -v latexmk >/dev/null || { echo "Missing latexmk. See README.md local setup."; exit 1; }
	@command -v pdflatex >/dev/null || { echo "Missing pdflatex. See README.md local setup."; exit 1; }
	@command -v bibtex >/dev/null || { echo "Missing bibtex. See README.md local setup."; exit 1; }
	@command -v kpsewhich >/dev/null || { echo "Missing kpsewhich. Install a complete TeX Live distribution."; exit 1; }
	@kpsewhich tcolorbox.sty >/dev/null || { echo "Missing tcolorbox.sty. Install texlive-latex-extra."; exit 1; }
	@kpsewhich plainnat.bst >/dev/null || { echo "Missing plainnat.bst. Install the recommended/bibliography TeX packages."; exit 1; }
	@test -f assets/logos/VGU-Logo.png || { echo "Missing assets/logos/VGU-Logo.png."; exit 1; }
	@echo "LaTeX toolchain and required report assets are available."

clean:
	$(LATEXMK) -C -outdir=$(BUILD) $(MAIN).tex
	$(LATEXMK) -C -outdir=$(BUILD) $(FINAL).tex
