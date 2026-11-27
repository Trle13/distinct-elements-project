# Project 9: Distinct Elements Midterm Report

LaTeX source for the Advanced Algorithms Project 9 midterm paper replication
checkpoint. The report preserves the completed mathematical proof and contains
explicit draft placeholders for team material that still requires verified
code, experiments, or review. It shares the combined repository environment
documented in the [root README](../README.md).

## Quick start

After opening a terminal in the combined repository root, run:

```bash
make doctor
make report
```

`make doctor` checks the LaTeX commands, required packages, and VGU logo. The
draft PDF is written to `build/main.pdf`.

Do not compile an individual file under `sections/`. The root document is
always `main.tex` for the editable draft and `final.tex` for the placeholder-free
layout check.

## GitHub Codespaces

The combined repository includes root-level `.devcontainer/` settings with the
complete Python and LaTeX toolchains. A teammate does not need to install
Python or LaTeX locally when using Codespaces.

1. Push the combined project as the root of a GitHub repository.
2. On the repository page, select **Code**, then **Codespaces**, then
   **Create codespace on this branch**.
3. Wait for the container setup to finish. The first build takes longer because
   the TeX packages are installed into the development container.
4. The setup automatically creates `.venv`, installs all Python dependencies,
   checks the LaTeX toolchain, and builds the report.
5. Open `distinct-elements-report/build/main.pdf` in the editor. The installed
   LaTeX Workshop extension can display it in a VS Code tab.

If the automatic build was interrupted, open the Codespaces terminal and run:

```bash
make doctor
make report
```

After changing the root `.devcontainer/Dockerfile` or `devcontainer.json`, use
**Codespaces: Rebuild Container** from the command palette.

## Local setup

### Option A: VS Code Dev Containers

This is the closest local equivalent to Codespaces and avoids installing TeX on
the host machine.

1. Install Docker Desktop, VS Code, and the **Dev Containers** VS Code extension.
2. Clone the repository and open the combined project root in VS Code.
3. Run **Dev Containers: Reopen in Container** from the command palette.
4. Wait for the environment setup and report build to complete.

The development container and Codespaces use the same checked-in configuration.

### Option B: Ubuntu or Windows Subsystem for Linux

Install the packages used by the report:

```bash
sudo apt-get update
sudo apt-get install -y \
  latexmk \
  lmodern \
  make \
  texlive-bibtex-extra \
  texlive-fonts-recommended \
  texlive-latex-base \
  texlive-latex-extra \
  texlive-latex-recommended
```

Then build from the combined repository root:

```bash
make doctor
make report
```

For Windows teammates, WSL 2 with Ubuntu is the recommended native workflow.
Clone the repository inside the WSL filesystem, rather than under `/mnt/c`, for
faster compilation and more predictable file permissions.

### Option C: macOS

Install a TeX distribution and ensure `/Library/TeX/texbin` is on `PATH`. With
Homebrew, one suitable installation is:

```bash
brew install --cask mactex-no-gui
eval "$(/usr/libexec/path_helper -s)"
make doctor
make report
```

If TeX was installed while the terminal was open, start a new terminal before
running `make doctor`.

### Without Make

When `latexmk`, pdfLaTeX, and BibTeX are installed but GNU Make is unavailable,
use the same command that the Makefile wraps:

```bash
latexmk -pdf \
  -interaction=nonstopmode \
  -halt-on-error \
  -file-line-error \
  -outdir=build \
  main.tex
```

Replace `main.tex` with `final.tex` to check the layout without placeholder
boxes.

## Build targets

| Command | Purpose | Output |
| --- | --- | --- |
| `make doctor` | Check commands, packages, and required assets | Terminal status |
| `make report` | Build the editable draft with placeholder boxes | `distinct-elements-report/build/main.pdf` |
| `make report-final` | Build with placeholder boxes suppressed | `distinct-elements-report/build/final.pdf` |
| `make watch-report` | Rebuild the draft whenever a source file changes | `distinct-elements-report/build/main.pdf` |
| `make clean-report` | Remove generated LaTeX files | `distinct-elements-report/build/` contents |

Suppressing placeholders does not make an incomplete section complete. Replace
each placeholder with reviewed content before using final-mode output for a
submission.

Generated files stay under `build/` and are excluded from Git. Teammates should
commit LaTeX sources, references, and reviewed figures or tables, not local PDF
build artifacts.

## Overleaf

Upload the `distinct-elements-report/` folder as an Overleaf project and select
`main.tex` as the main document with the pdfLaTeX compiler. All styles,
references, and the logo needed by the report are stored inside that folder;
no `/mnt/c` or parent-workspace path is used.

## Common problems

- **`latexmk: command not found`:** install the packages for the selected local
  setup or reopen the project in the development container.
- **A `.sty` or `.bst` file is missing:** run `make doctor`. On Ubuntu/WSL,
  reinstall the listed TeX Live package groups.
- **References show as `??`:** use `make clean-report`, then `make report`. `latexmk`
  automatically runs the required pdfLaTeX and BibTeX passes.
- **The logo is missing:** confirm that
  `assets/logos/VGU-Logo.png` exists with the same capitalization.
- **Codespaces setup failed halfway:** rebuild the container, then run
  `make setup && make doctor && make report` from the combined project root.
- **A section file does not compile:** build `main.tex`; section files are not
  standalone documents.

## Draft workflow

`metadata.tex` selects draft mode unless `final.tex` defines
`\ReportFinalBuild`. In source files, `\ReportPlaceholder` records:

- the responsible work package or team;
- the content that must be written; and
- the evidence required before the claims may be included.

Do not replace a box with prose until its referenced code, tests, experimental
artifacts, and review evidence have been verified. The three baseline slots are
deliberately generic: exact reference counter, approximate baseline A, and
approximate baseline B.

## Repository layout

- `sections/02-proof-analysis.tex` and
  `appendices/supplementary-probability.tex` are frozen proof sources.
- `vgu-report.sty` contains the adapted VGU page design and draft interface.
- `assets/logos/VGU-Logo.png` is the vendored report logo.
- `figures/` and `tables/` are reserved for verified generated artifacts.
- Root `.devcontainer/` defines the combined Codespaces and Dev Containers environment.
- `ATTRIBUTION.md` records the visual-template source and license.

## Branch workflow

Manage branches from the combined repository root. Keep the submitted
checkpoint on a `midterm` branch, then create `final` from the accepted midterm
state before adding large-scale and real-stream experiments or the selected
sliding-window or multi-stream extension.
