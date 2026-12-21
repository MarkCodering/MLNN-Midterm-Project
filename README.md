# Name That LLM

**University of London · Machine learning midterm**

Which language model wrote a passage? This notebook studies what changes when a classifier can compare several answers to the same prompt. It uses classical machine learning throughout. Start with the [annotated report](report/main.pdf), follow the [executed notebook](starter-notebook-for-name-that-llm-competition.ipynb), or check the [recorded metrics](results/metrics.json).

<!-- results:start -->
<!-- results:end -->

The most direct comparison is B versus C. Both use the same SVM margins. C assigns a distinct model to each answer in a recovered group. D adds several representations and a different classifier. E adds external classifiers, a direct vote and stronger ridge regularisation. The final comparison cannot isolate the contribution of any one change.

## How it works

1. **Recover prompts.** Cluster each held-out batch by topic words. Only the training side supplies known prompt IDs.
2. **Compare answers.** Subtract the group mean in word, character, skeleton, style and external score representations. This removes shared components, though topic effects can survive.
3. **Combine evidence.** Fit kernel ridge regression to the training labels. Groups with fewer than four answers use an uncentred fallback.
4. **Assign labels jointly.** Solve the rectangular assignment problem with SciPy. Each model can appear at most once per inferred group. A partial group can leave labels unused.

The prediction batch influences vocabulary, normalisation, clustering and assignment. This is a transductive evaluation. The example test rows check the submission format only.

## Repository map

~~~
.
├── starter-notebook-for-name-that-llm-competition.ipynb
├── data/                          local inputs, ignored
├── pyproject.toml                 environment and notebook dependencies
├── uv.lock
├── report/
│   ├── main.tex                   editable report and review switch
│   ├── references.bib             papers, books, software and datasets
│   ├── results.tex                generated score macros and tables
│   ├── figures/                    generated PDF plots
│   └── main.pdf                   compiled review copy
├── results/metrics.json           observations and separate historical notes
├── scripts/export_results.py      metrics to LaTeX
├── src/mlnn_midterm_project/      unused package placeholder
└── submission.parquet             generated example predictions, ignored
~~~

## Reproduce the run

Start in the repository root with [uv](https://docs.astral.sh/uv/). The project pins Python 3.11. The development dependencies include Jupyter's kernel and notebook executor.

~~~sh
uv sync
~~~

### Get the inputs

For a fresh checkout, sign in to [Kaggle](https://www.kaggle.com/competitions/name-that-llm), review and accept the competition terms, and configure the [Kaggle CLI](https://github.com/Kaggle/kaggle-cli). Skip the downloads when the files are already present.

~~~sh
mkdir -p data/external/name-that-llm-open-pool
kaggle competitions download name-that-llm -p data --unzip
kaggle datasets download crtproduction/name-that-llm-open-pool \
  -p data/external/name-that-llm-open-pool --unzip
~~~

Check for these paths before starting a non-interactive run.

~~~text
data/train.csv
data/test.csv
data/external/name-that-llm-open-pool/ntl_open_pool.parquet
~~~

Keep the top-level data directory real. Recursive discovery under Python 3.11 can skip symlinked directories. The external directory may point to an existing pool. On Kaggle, attach the competition and pool as inputs. The notebook also searches the Kaggle mounts.

### Execute once

Allow about half an hour on an 8 GB laptop, possibly longer if memory is tight. Run one notebook at a time. The lexical classifier is particularly memory-intensive. The timeout below applies to each cell.

~~~sh
uv run --with nbconvert --with ipykernel jupyter nbconvert \
  --to notebook --execute --inplace --ExecutePreprocessor.timeout=5400 \
  starter-notebook-for-name-that-llm-competition.ipynb
~~~

The notebook overwrites its saved outputs, metrics, plots and local submission. Without the pool the notebook falls back to competition data. In that case E repeats the no-pool path and the report exporter stops to prevent an incorrect headline. Before sharing an executed notebook, remove local directory prefixes from its first output.

### Build the PDF

Install [Tectonic](https://tectonic-typesetting.github.io/) if needed. On macOS use `brew install tectonic`. The first build may download TeX packages and fonts.

~~~sh
uv run python scripts/export_results.py
(cd report && tectonic main.tex)
~~~

Edit [main.tex](report/main.tex) and the [bibliography](report/references.bib). The exporter regenerates [results.tex](report/results.tex) from JSON. After any new experiment, check the README summary, data snapshot and interpretations against the new results.

## AI-assisted, student-authored

Student authorship requires completing the review. Earlier work recorded help from Claude Code with the experiments and initial draft. Codex reorganised notebook execution, documented the method, ran checks, added diagnostics and drafted report and README revisions. The report is a working draft for you to evaluate and rewrite.

- In the PDF, orange boxes mark draft passages. The margin asks what to explain, check or replace. In LaTeX, `\review[why]{text}` keeps the text when review mode is off.
- In the notebook, search for **REVIEW / Your turn** and `# REVIEW:`. Answer the prompts in your own words and compare your interpretation with the figures.
- Confirm the module, marking rules, anonymity requirements, word limit and AI policy from the current brief. Replace the identity fields as appropriate. Review the sources, verify the development log and revise the AI statement to describe what actually happened.
- After rewriting, change `\reviewtrue` to `\reviewfalse` near the top of the source and rebuild. Check the resulting PDF for unresolved fields. The switch hides the visual guidance only.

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
