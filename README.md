# Name That LLM

**University of London · Machine learning midterm**

Which language model wrote a passage? This project studies what changes when a classifier can compare several answers to the same prompt. It uses classical machine learning throughout.

| Read | Where |
| --- | --- |
| Report (submission copy) | [report/main.pdf](report/main.pdf) |
| Report (marked review copy) | [report/review.pdf](report/review.pdf) |
| Notebook with outputs (working copy) | [notebooks/name_that_llm.ipynb](notebooks/name_that_llm.ipynb) |
| Notebook without study prompts | [submission/name-that-llm.ipynb](submission/name-that-llm.ipynb) |
| Method, reproduction and checklist | [docs/README.md](docs/README.md) |
| Every measured number in the report | [results/metrics.json](results/metrics.json) |

<!-- results:start -->
**0.707 mean balanced accuracy** across five prompt-grouped folds on 2,699 passages from 18 models. The spread is the standard deviation across folds.

| Row | Method | Mean ± SD |
| --- | --- | ---: |
| A | Uniform guessing (expected) | 0.056 |
| B | Word TF-IDF + linear SVM | 0.263 ± 0.017 |
| C | Same margins + assignment | 0.318 ± 0.024 |
| D | PCKA on competition data | 0.490 ± 0.050 |
| E | PCKA with external classifiers | 0.707 ± 0.031 |

The earlier starter (0.367) and pairwise variant (0.728) are development notes only. Neither was reproduced here.
<!-- results:end -->

**PCKA** (Prompt-Centred Kernel Assignment) is this project's method. See [docs/method.md](docs/method.md).

The most direct comparison is B versus C. Both use the same SVM margins. C assigns a distinct model to each answer in a recovered group. D adds several representations and a different classifier. E adds external classifiers, a direct vote and stronger ridge regularisation. The final comparison cannot isolate the contribution of any one change.

## How it works

1. **Recover prompts.** Cluster each held-out batch by topic words. Only the training side supplies known prompt IDs.
2. **Compare answers.** Subtract the group mean in word, character, skeleton, style and external score representations. This removes shared components, though topic effects can survive.
3. **Combine evidence.** Fit kernel ridge regression to the training labels. Groups with fewer than four answers use an uncentred fallback.
4. **Assign labels jointly.** Solve the rectangular assignment problem with SciPy. Each model can appear at most once per inferred group. A partial group can leave labels unused.

The prediction batch influences vocabulary, normalisation, clustering and assignment. This is a transductive evaluation. The example test rows check the submission format only.

## Repository structure

```
.
├── notebooks/
│   └── name_that_llm.ipynb         working notebook: data, model, validation, outputs
├── submission/
│   └── name-that-llm.ipynb         [generated] notebook without study prompts
├── report/
│   ├── main.tex                    report source, builds the submission PDF
│   ├── review.tex                  builds the same text with review boxes
│   ├── references.bib              papers, books, software and datasets
│   ├── results.tex                 [generated] score macros and tables
│   ├── figures/                    [generated] PDF plots
│   ├── main.pdf                    [generated] submission copy
│   └── review.pdf                  [generated] marked review copy
├── results/
│   └── metrics.json                [generated] every score in the report
├── scripts/
│   ├── export_results.py           results/metrics.json -> report/results.tex
│   └── make_submission.py          working notebook -> submission copy
├── tests/
│   └── test_report.py              checks the report source, numbers and PDF build
├── docs/                           method, reproduction guide, submission checklist
├── src/mlnn_midterm_project/       unused package placeholder
├── data/                           not in git: competition data and external pool
└── pyproject.toml, uv.lock         Python environment
```

Do not edit `[generated]` files by hand. [docs/reproducing.md](docs/reproducing.md) shows which step writes each one.

## Reproduce the run

Start in the repository root with [uv](https://docs.astral.sh/uv/). The project pins Python 3.11. The development dependencies include Jupyter's kernel and notebook executor.

```sh
uv sync
```

### Get the inputs

For a fresh checkout, sign in to [Kaggle](https://www.kaggle.com/competitions/name-that-llm), review and accept the competition terms, and configure the [Kaggle CLI](https://github.com/Kaggle/kaggle-cli). Skip the downloads when the files are already present.

```sh
mkdir -p data/external/name-that-llm-open-pool
kaggle competitions download name-that-llm -p data --unzip
kaggle datasets download crtproduction/name-that-llm-open-pool \
  -p data/external/name-that-llm-open-pool --unzip
```

The recorded run used pool release v22 (478,404 passages, Kaggle version 24). The command above fetches the latest release, which has more rows, so a fresh run may give different scores for row E.

Check for these paths before starting a non-interactive run.

```text
data/train.csv
data/test.csv
data/external/name-that-llm-open-pool/ntl_open_pool.parquet
```

Keep the top-level data directory real. Recursive discovery under Python 3.11 can skip symlinked directories. The external directory may point to an existing pool. On Kaggle, attach the competition and pool as inputs. The notebook also searches the Kaggle mounts.

### Execute once

Recorded runs on an 8 GB laptop took from about half an hour to just over two hours, depending on available memory. Run one notebook at a time. The lexical classifier is particularly memory-intensive. The timeout below applies to each cell.

```sh
uv run --with nbconvert --with ipykernel jupyter nbconvert \
  --to notebook --execute --inplace --ExecutePreprocessor.timeout=10800 \
  notebooks/name_that_llm.ipynb
```

The notebook overwrites its saved outputs, metrics, plots and local submission. Without the pool the notebook falls back to competition data. In that case E repeats the no-pool path and the report exporter stops to prevent an incorrect headline. Before sharing an executed notebook, remove local directory prefixes from its first output.

### Build the submission files

Install [Tectonic](https://tectonic-typesetting.github.io/) if needed. On macOS use `brew install tectonic`. The first build may download TeX packages and fonts.

```sh
uv run python scripts/export_results.py
uv run python scripts/make_submission.py
(cd report && tectonic main.tex && tectonic review.tex)
```

Edit [main.tex](report/main.tex) and the [bibliography](report/references.bib). The exporter regenerates [results.tex](report/results.tex) from JSON. After any new experiment, check the README summary, data snapshot and interpretations against the new results.

Check the report and README from the repository root:

```bash
uv run python -m unittest discover -s tests -v
```

Tests that need `tectonic` or `pdftotext` are skipped if the tool is missing.

## AI-assisted, student-authored

Earlier work recorded help from Claude Code with the experiments and initial draft. Codex reorganised notebook execution, documented the method, ran checks, added diagnostics and drafted report and README revisions. Claude Code then prepared the submission build. The highlighted report passages are AI-drafted until I have rewritten them.

- In `report/review.pdf`, orange boxes mark draft passages. The margin asks what to explain, check or replace. In LaTeX, `\review[why]{text}` keeps the text in the submission copy.
- In the notebook, search for **REVIEW / Your turn** and `# REVIEW:`. Answer the prompts in your own words and compare your interpretation with the figures.
- Confirm the module, marking rules, anonymity requirements, word limit and AI policy from the current brief. Fill in the identity fields at the top of `report/main.tex`. Empty fields are left out of the PDF. Review the sources, verify the development log and revise the AI statement to describe what actually happened.
- After rewriting, rebuild with the commands above. The clean copies hide the markers only. They do not show that the review is finished.

### Learning checklist

- [ ] Explain why a row split changes the task even when class counts barely change.
- [ ] Derive the centred kernel for two passages and identify what topic information can survive.
- [ ] Explain why kernel trace scaling and ridge regularisation solve different problems.
- [ ] Find a case where joint assignment changes a prediction. Explain when it could hurt.
- [ ] Read one confusion in both directions and recompute a class recall from the counts.
- [ ] Explain why perfect cluster purity can coincide with poor recovery.
- [ ] Identify which changes are confounded in D versus E and propose a cleaner experiment.
- [ ] Describe a holdout design that accounts for tuning on the reported folds.

## Data and licensing

- [Name That LLM](https://www.kaggle.com/competitions/name-that-llm) is the Kaggle competition source. Check the competition rules for access, reuse and submission conditions.
- [Name That LLM Open Pool](https://www.kaggle.com/datasets/crtproduction/name-that-llm-open-pool) by Carrot Production (crtproduction) is credited under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). This analysis filters candidate labels and samples by weight. Check any source-specific terms on the dataset page.
- Both input datasets and the generated predictions stay out of Git. The data licence does not specify a licence for the coursework code.
