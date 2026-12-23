# Name That LLM: attributing text to 18 LLMs with classical machine learning

Given a short essay-style passage, predict which of **18 large language models** wrote it. The task is the Kaggle competition [*Name That LLM*](https://www.kaggle.com/competitions/name-that-llm), scored by balanced accuracy.

This is the midterm coursework for **CM3015 Machine Learning and Neural Networks** (BSc Computer Science, University of London). It deliberately uses **classical machine learning only**, with no neural networks.
<!-- REVIEW: confirm the module code/title and add your name / student number if the brief asks for it here. -->

**Start here:** [report (PDF)](report/main.pdf) · [notebook with outputs](notebooks/name_that_llm.ipynb) · [documentation](docs/README.md)

## Results

Prompt-grouped 5-fold cross-validation, so no prompt appears in both training and validation:

| Row | Model | Balanced accuracy |
|---|---|---|
| A | Chance (1/18) | 0.056 |
| B | TF-IDF word 1–2-grams + `LinearSVC` | 0.263 ± 0.017 |
| C | B + one-model-per-prompt assignment | 0.318 ± 0.024 |
| D | PCKA, `train.csv` only | 0.490 ± 0.050 |
| **E** | **PCKA + four models trained on an external pool (final)** | **0.707 ± 0.031** |

**PCKA** (Prompt-Centred Kernel Assignment) is this project's method. It groups passages that answer the same prompt, subtracts what each group has in common so that style remains, and matches passages to models one-to-one. See [docs/method.md](docs/method.md).

The hyperparameters were tuned on these same folds, so the scores are somewhat optimistic. The numbers come from [`results/metrics.json`](results/metrics.json).

## Repository structure

```
.
├── notebooks/
│   └── name_that_llm.ipynb    the whole pipeline: data, model, validation, submission
├── scripts/
│   └── export_results.py      results/metrics.json -> report/results.tex
├── results/
│   └── metrics.json           [generated] every score in the report
├── report/
│   ├── main.tex               report source
│   ├── WRITING_GUIDE.md       what each section needs, style rules, LaTeX recipes
│   ├── references.bib         bibliography
│   ├── results.tex            [generated] LaTeX macros and tables
│   ├── figures/               [generated] PDF figures
│   └── main.pdf               [generated] compiled report
├── tests/
│   └── test_report.py         checks the report source, numbers and PDF build
├── docs/                      method, reproduction guide, submission checklist
├── data/                      not in git: competition data and external pool
└── pyproject.toml, uv.lock    Python environment
```

Do not edit `[generated]` files by hand. [docs/reproducing.md](docs/reproducing.md) shows which step writes each one.

## Quick start

Needs [uv](https://docs.astral.sh/uv/). Run from the repository root:

```bash
uv sync                                    # Python environment

# Download the data into data/ first: see docs/reproducing.md, step 2

uv run jupyter nbconvert --to notebook --execute --inplace \
    --ExecutePreprocessor.timeout=-1 notebooks/name_that_llm.ipynb   # about 31 min
uv run python scripts/export_results.py    # numbers for the report
cd report && tectonic main.tex             # report/main.pdf
```

To rebuild only the report, skip the data and the notebook: the generated results are committed.

## Documentation

| Page | Read it to |
|---|---|
| [docs/method.md](docs/method.md) | understand the pipeline and find each step in the notebook |
| [docs/reproducing.md](docs/reproducing.md) | set up, download the data, run everything, fix common problems |
| [report/WRITING_GUIDE.md](report/WRITING_GUIDE.md) | finish the report: section checklist, style rules, LaTeX recipes |
| [docs/submission-checklist.md](docs/submission-checklist.md) | see how AI was used and what is left to do before submitting |

## Data and licences

Neither dataset is included in this repository.

- **Competition data:** Kaggle *Name That LLM*, CC BY-SA 4.0.
- **External data:** [*Name That LLM Open Pool*](https://www.kaggle.com/datasets/crtproduction/name-that-llm-open-pool) by Carrot Production, CC BY-SA 4.0 (individual rows carry their own source licences). Version v22 (478,404 passages) was used.
