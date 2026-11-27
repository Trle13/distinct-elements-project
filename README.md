# Distinct Elements in Streams

## Course information

| | |
| --- | --- |
| **Institution** | Vietnamese-German University (VGU) |
| **Programme** | Master of Computer Science |
| **Course** | Advanced Algorithms |
| **Semester** | Winter Semester 2026 |
| **Project** | Project 9 — Counting Distinct Elements in a Stream with a Textbook Sampling Algorithm |

## Team members

| Student | Student ID |
| --- | --- |
| Tôn Thất Nhật Minh | 21026029 |
| Phạm Việt Hoàng | 21026010 |
| Nguyễn Đức Lộc | 21026007 |
| Lê Vũ Thanh Trúc | 21026022 |

This repository implements Advanced Algorithms Project 9, **Counting Distinct
Elements in a Stream with a Textbook Sampling Algorithm**, and combines its
experiment pipeline with the LaTeX replication report. The authoritative
requirements are in the [course project brief](../docs/advanced_algorithms_projects.pdf).

The project replicates Chakraborty, Vinodchandran, and Meel's *Distinct
Elements in Streams: An Algorithm for the (Text) Book* (ESA 2022,
[DOI 10.4230/LIPIcs.ESA.2022.34](https://doi.org/10.4230/LIPIcs.ESA.2022.34),
[extended version](https://arxiv.org/abs/2301.10191)). Its core estimator keeps
a random sample of the distinct elements seen so far at a common sampling
probability `p`. When the sample grows beyond its threshold, the algorithm
halves `p` and subsamples the retained elements; its final estimate is the
sample size divided by `p`. The project studies the resulting
$(\varepsilon,\delta)$ guarantee, the $O(\varepsilon^{-2}\log(m/\delta))$
sample threshold, and practical accuracy, space, and update-time behavior.

The repository root is the shared project and environment boundary. Use one
Python virtual environment at `.venv/` for experiments, analysis, and tests;
do not create separate virtual environments inside the two subdirectories.

## Project scope

The course brief assigns 10% to the middle checkpoint, 15% to the final
software package and paper, and 5% to the presentation and defense. The final
scope extends the middle scope; it does not replace it.

### Middle Scope — paper replication checkpoint (10%)

The middle checkpoint establishes the algorithmic and theoretical foundation:

- Implement the paper's sampling estimator from scratch and verify it with
  unit tests.
- Implement an exact hash-set counter as the reference result for experiments.
- Give a self-contained proof of correctness and the space/time bounds,
  including the Chernoff-bound and union-bound steps and the role of the
  $\varepsilon^{-2}\log(m/\delta)$ threshold.
- State the assumptions explicitly, including repeated elements and stream
  order, and test relevant adversarial-order cases.
- Run a first empirical accuracy study on synthetic streams, comparing errors
  with the configured $\varepsilon$ and $\delta$ targets.

The current repository contains this foundation: the CVM paper estimator, an
exact counter, unit tests, synthetic stream generators, E1/E2/E5 experiments,
threshold and stream-order studies, a live replay, and the proof/report source.
The report remains a working draft until all claims are backed by reviewed
experimental artifacts.

### Final Scope — software package, paper, and defense (20%)

The final submission completes the benchmark and paper requirements:

- Add at least two classical distinct-count estimators, such as
  Flajolet–Martin/HyperLogLog and k-minimum values (KMV), alongside the paper
  estimator and exact counter.
- Include at least one off-the-shelf baseline, as required by the course-wide
  project rules, and document which components are implemented from scratch.
- Instrument stored elements, estimator memory, update time, and the paper
  estimator's number of halvings.
- Run each accuracy configuration thousands of times, plot the observed error
  distribution against $\varepsilon$ and $\delta$, estimate the empirical
  failure probability, and assess how conservative the theoretical threshold
  is.
- Benchmark all estimators on synthetic and real streams, such as Zipf data
  and network or web logs, and compare accuracy, space, and update time.
- Deliver a production-ready, documented benchmark library and a final paper
  explaining where empirical results agree or disagree with the paper and how
  tight its proven bounds are.
- Demonstrate live estimation on a high-rate stream and defend the key
  probability bound during the presentation.

The remaining core final-scope work is the two additional estimators, the
off-the-shelf comparison, real-stream datasets, full cross-estimator
benchmarks, and the evidence-backed final report. Extending the estimator to
sliding windows or mergeable estimates is explicitly optional stretch work.

## Repository layout

```text
distinct-element-counting-code/  estimators, streams, experiments, and tests
distinct-elements-report/        LaTeX report, bibliography, figures, and tables
.devcontainer/                    combined Python and LaTeX development image
pyproject.toml                    Python version and all Python dependencies
Makefile                          root-level development commands
```

The experiment and report directories retain their own READMEs for detailed
usage and design notes.

## Quick start

Python 3.10 or newer and a LaTeX distribution are required. From this
repository root, create the single environment and install every Python
dependency declared by the project:

```bash
make setup
```

This creates `.venv/` and installs NumPy, pandas, Matplotlib, and pytest. The
dependencies are deliberately part of the default installation, so no extras
or dependency-group flags are needed. Activate the environment when running
commands manually:

```bash
source .venv/bin/activate
```

If [`uv`](https://docs.astral.sh/uv/) is available, the equivalent setup is:

```bash
uv sync
```

`uv sync` also creates and uses the root `.venv/` by default.

## Common commands

Run these commands from the repository root:

| Command | Purpose |
| --- | --- |
| `make setup` | Create `.venv` and install all Python dependencies |
| `make test` | Run the experiment test suite |
| `make experiments` | Run all configured experiments (E1, E2, and E5) |
| `make analyze` | Generate summaries and figures from available results |
| `make replay` | Run the live synthetic-stream demonstration |
| `make doctor` | Check the report's LaTeX toolchain and required assets |
| `make report` | Build the draft report at `distinct-elements-report/build/main.pdf` |
| `make report-final` | Build the placeholder-free layout at `distinct-elements-report/build/final.pdf` |
| `make clean-report` | Remove generated LaTeX build files |

To run only selected experiments, activate `.venv` and run from the experiment
directory so its top-level Python packages are importable:

```bash
cd distinct-element-counting-code
python -m experiments.run_all E1
python -m experiments.run_all E2 E5
```

Experiment outputs are written below `distinct-element-counting-code/results/`
and `distinct-element-counting-code/figures/`.

## Report toolchain

Python dependencies live in `.venv`, but LaTeX itself is an operating-system
toolchain. On Ubuntu or WSL, install it with:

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

Alternatively, open the repository root in a GitHub Codespace or VS Code Dev
Container. The checked-in container installs Python and LaTeX, creates the
root `.venv`, installs all Python dependencies, checks the report toolchain,
and builds the draft report.

## Report template and attribution

The report design is based on Willian Chamma's
[Template para Anotações de Aula - UTFPR](https://www.overleaf.com/latex/templates/template-para-anotacoes-de-aula-utfpr/nvhqbmhdzqrg)
from Overleaf, published under the CC BY 4.0 license. The local
`distinct-elements-report/vgu-report.sty` independently implements the adapted
institutional header, rule, typography, and footer; it does not import the
template's original style file. See the report's
[ATTRIBUTION.md](distinct-elements-report/ATTRIBUTION.md) for full attribution
and logo provenance.
