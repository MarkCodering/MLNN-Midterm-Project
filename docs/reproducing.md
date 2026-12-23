# Reproducing the results

Run every command from the repository root unless a step says otherwise.

## What produces what

```
data/  ──►  notebooks/name_that_llm.ipynb  ──►  results/metrics.json  ──►  scripts/export_results.py  ──►  report/results.tex ──┐
                                           ├─►  report/figures/*.pdf  ─────────────────────────────────────────────────────────┼──►  report/main.pdf
                                           └─►  submission.parquet (not in git)            report/main.tex, references.bib  ───┘
```

After changing the notebook, run steps 3 and 4. After changing only the report text, run step 4.

## 1. Environment

Install [uv](https://docs.astral.sh/uv/), then:

```bash
uv sync
```

This installs the locked packages, using the Python version in `.python-version` (3.11).

## 2. Data

You need a Kaggle account, the [Kaggle CLI](https://github.com/Kaggle/kaggle-api), and to have accepted the competition rules on Kaggle.

```bash
mkdir -p data/external/name-that-llm-open-pool
kaggle competitions download -c name-that-llm -p data
unzip -o data/name-that-llm.zip -d data
kaggle datasets download -d crtproduction/name-that-llm-open-pool \
    -p data/external/name-that-llm-open-pool --unzip
```

The notebook expects:

```
data/
├── train.csv        id, prompt_id, text, model
├── test.csv         id, text   (3 example rows; Kaggle swaps in the hidden test set)
└── external/name-that-llm-open-pool/
    └── ntl_open_pool.parquet
```

The reported scores use version v22 of the pool. A later version may give different numbers.

## 3. Notebook

```bash
uv run jupyter nbconvert --to notebook --execute --inplace \
    --ExecutePreprocessor.timeout=-1 notebooks/name_that_llm.ipynb
```

This takes about 31 minutes on an 8 GB laptop, 29 of them training the pool models. Close other heavy programs first.

It overwrites the notebook's outputs, `results/metrics.json` and `report/figures/*.pdf`, and writes `submission.parquet` to the repository root.

**On Kaggle:** upload the notebook and attach the competition data and the open pool dataset. The notebook finds both under `/kaggle/input`.

## 4. Report

Install [Tectonic](https://tectonic-typesetting.github.io/) (`brew install tectonic`), then:

```bash
uv run python scripts/export_results.py
cd report && tectonic main.tex
```

With TeX Live, use `latexmk -pdf main.tex` instead of `tectonic main.tex`.

Then check the report from the repository root:

```bash
uv run python -m unittest discover -s tests -v
```

Tests that need `tectonic` or `pdftotext` are skipped if the tool is missing.

## Troubleshooting

| Problem | Cause and fix |
|---|---|
| The notebook asks for a data directory, or fails on `input()` | `train.csv` and `test.csv` were not found. Check that both are in `data/`. |
| It prints `External pool: not found` | The pool file is missing from `data/external/`. The run continues, but row E will not reach the reported score. |
| The machine swaps or the kernel dies | The pool models need several GB of memory. Close other programs, or lower `POOL_PER_CLASS_LEX` and `POOL_PER_CLASS`, which changes the scores. |
| The report's pool-model table is empty and rows D and E match | The last notebook run did not find the pool. Rerun with it, or restore the committed results with `git checkout results report/figures`, then repeat step 4. |
