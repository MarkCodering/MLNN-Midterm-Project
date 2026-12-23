# Method: Prompt-Centred Kernel Assignment (PCKA)

This is a short guide to the pipeline and where it lives in [`notebooks/name_that_llm.ipynb`](../notebooks/name_that_llm.ipynb). Section 5 of the [report](../report/main.pdf) has the equations and all hyperparameters.

## The idea

Two facts about the data drive the design:

- **Test prompts are new.** A classifier that learns *topics* learns nothing useful for the test set.
- **Each model answered each prompt at most once.** Passages that answer the same prompt must therefore have different authors.

PCKA uses the first fact to remove topic from the features, and the second to label each prompt's passages jointly.

## The steps

| Step | What happens | Notebook function |
|---|---|---|
| 1. Pool models | Train four classifiers on about 478k external passages. Each gives 18 scores per passage. | `load_pool`, `fit_pool_models` |
| 2. Recover prompt groups | Cluster passages by topic words, with at most 18 per cluster. No labels are used. | `recover_prompt_groups` |
| 3. Build views | Describe each passage by word n-grams, character n-grams, a topic-free skeleton, 294 style features and the pool scores. | `build_kernels`, `skeleton`, `style_features` |
| 4. Centre by prompt | Subtract the group mean from every view. The shared topic cancels and style remains. | `_center`, `_group_mean_operator` |
| 5. Classify | Sum the centred kernels and fit kernel ridge regression on `train.csv`. | `pcka_predict` |
| 6. Assign | Match passages to models one-to-one within each group (Hungarian algorithm). | `assign_within_groups` |

The **skeleton** keeps frequent words and punctuation and replaces every other word with a shape tag, such as `w_ing`. It captures syntax and rhythm without topic.

Passages in groups smaller than 4 have too few prompt-mates to centre, so they use the uncentred kernels.

## The pool models

| Name | Features | Classifier |
|---|---|---|
| `word` | word 1–2-grams and punctuation | linear SVM |
| `lex` | word 1–2-grams and character 2–5-grams | linear SVM |
| `skel` | skeleton 1–4-grams | linear SVM |
| `trees` | 294 style features | gradient-boosted trees |

Without the pool file the notebook still runs, but step 1 is skipped and the full model is the same as row D of the results.

## Validation

`GroupKFold` with five folds keeps all answers to a prompt on the same side of the split. The prompt ids of the held-out fold are not given to the model. It has to recover the groups from the text, as it would on the test set.

## Where it still fails

Most remaining errors are confusions within a model family:

- Gemini 3.7 Flash and 3.8 Flash
- GLM 5.3 and 5.3-flash
- GPT-5.6 sol and terra

The exception is `claude-fable-5`, which is confused with the two GLM models. These three have the lowest recall, 0.36–0.42. Sections 6 and 7 of the report cover the errors and limitations.
