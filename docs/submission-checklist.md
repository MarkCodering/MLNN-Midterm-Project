# AI use and submission checklist

## Using AI to learn, not to do it for me

AI tools (Claude, through Claude Code) helped with this repository: experiment code, comments, the analysis cells, and a **first draft** of the report, the README and these docs. To keep the work my own, everything that needs my judgement is marked:

| Where | Marker | Meaning |
|---|---|---|
| `report/main.tex` | orange `\review{...}` boxes, listed on page 1 of the PDF | a question to answer, a fact or citation to check, or a passage to rewrite |
| `report/main.tex` | blue text (`aidraft` environment) | AI-drafted prose to rewrite in my own words |
| notebook | `> **REVIEW (your turn):**` cells and `# REVIEW:` comments | concepts to explain in my own words |

## Before submission

- [ ] Answer or resolve every review box. Rewrite every blue paragraph.
- [ ] Fill in the name and student number in `report/main.tex`.
- [ ] Check every reference in `report/references.bib` against the original source.
- [ ] Re-run the notebook, then `scripts/export_results.py`, so the numbers are from my final run.
- [ ] Set `\reviewfalse` in `report/main.tex`, rebuild, and check that no markers remain in the PDF.
- [ ] Make the AI-use statement (report Appendix A) accurate and compliant with the module's policy.
- [ ] Check the word or page limit in the coursework brief.

## Learning checklist

Can I explain these without notes?

- [ ] Why a shuffled k-fold would overestimate the score here, and why `GroupKFold` by prompt fixes it.
- [ ] What prompt-centring does, and the identity (I − G) K (I − G)ᵀ.
- [ ] How kernel ridge regression turns a kernel into class scores, and what λ controls.
- [ ] Why the Hungarian assignment helps more than an independent argmax.
- [ ] What stacking is, and why the pool models' scores must be out-of-sample for `train.csv`.
- [ ] Why tuning hyperparameters on the reported CV folds makes the estimate optimistic.
