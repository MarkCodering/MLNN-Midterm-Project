# Writing guide for the report

This guide helps you turn the draft in [`main.tex`](main.tex) into your own report. It gives questions and rules, not text to paste in. The words, and the judgement behind them, should be yours.

**Check your brief first.** The coursework brief is not in this repository. Every length and structure suggestion below is general advice. If the brief says something different, follow the brief.

## 1. Order of work

1. **Method** and **Results**: you know what you did and what came out.
2. **Discussion**: what the results mean.
3. **Related Work** and **Introduction**: now you know what the report has to set up.
4. **Conclusion**, then the **Abstract**, last of all.

For each section: read the blue text, close it, write your version from memory, then compare the two for missing facts. This works better than editing the blue text word by word. When a section is done, delete its `\review{...}` boxes and its `\begin{aidraft}` and `\end{aidraft}` lines.

## 2. Section by section

Lengths assume a report of about 4,000 words. **Check your brief.**

| Section | Its job | Length (words) |
|---|---|---|
| Abstract | The whole report in one paragraph | 150–200 |
| 1 Introduction | Why the problem matters and what you did | 300–400 |
| 2 Related Work | What others did and what is missing for this task | 350–450 |
| 3 Data and Task | What the data is and how success is measured | 350–450 |
| 4 Evaluation Protocol | Why the scores can be trusted | 200–300 |
| 5 Method | Enough detail for someone to rebuild it | 900–1,200 |
| 6 Experiments and Results | What happened, with evidence | 400–600 |
| 7 Discussion | Why it happened, and the limits | 500–700 |
| 8 Conclusion | The answer, and what comes next | 100–150 |

### Abstract
- **Answer:** What is the task? Why is it hard? What is your main idea? What is the main score, and compared with what?
- **Avoid:** citations, undefined abbreviations, results that are not in the report.
- **Review box:** the one directly after the abstract.

### 1 Introduction
- **Answer:** Who needs to know which model wrote a text? What makes this data set unusual? What question do you ask? What did you contribute?
- **Avoid:** a long history of AI, and claims that the report does not support later.
- **Review box:** motivation and required structure, at the end of the section.

### 2 Related Work
- **Answer:** What did each paper do? What does it *not* handle that you need? Which idea did you take from it?
- **Avoid:** a list of summaries with no comparison, and citing papers you have not read.
- **Review box:** which papers to read first, at the end of the section.

### 3 Data and Task
- **Answer:** How many passages, models and prompts are there? What does Figure 1 show? Where does the external pool come from, and what are its risks? Why use balanced accuracy?
- **Avoid:** describing a figure without saying what it means.
- **Review boxes:** Figure 1 and the model families (3.1); licence and pool weights (3.2).

### 4 Evaluation Protocol
- **Answer:** Why group the folds by prompt? What would a shuffled split get wrong? What still makes the estimate optimistic?
- **Avoid:** saying "no leakage" without explaining how you prevented it.
- **Review box:** hyperparameters tuned on the same folds.

### 5 Method
- **Answer, for each step:** What goes in and what comes out? Why is the step needed? What does each symbol mean? Which setting did you choose, and how?
- **Avoid:** equations with no sentence of explanation, and results (they belong in Section 6).
- **Review boxes:** stylometric features (5.1); split and mixed clusters (5.3); deriving the centring equation (5.4); a worked assignment example (5.6).

### 6 Experiments and Results
- **Answer:** What changes between one row of Table 3 and the next? How big is each gain compared with the spread over folds? Which models are easy, and which are hard? Which results can the notebook reproduce?
- **Avoid:** repeating every number in a table. Point out the two or three that matter.
- **Review boxes:** rewriting the ablation paragraph (6.1); checking the experiment log (6.3).

### 7 Discussion
- **Answer:** Why did the main ideas work? Which errors remain, and what might cause them? What failed, and what did you learn? How could the scores be wrong?
- **Avoid:** repeating Section 6, and presenting a guess as a fact.
- **Review boxes:** the error-analysis claims (7.2); the most surprising dead end (7.3); the source for 0.73 and the run time (7.4).

### 8 Conclusion
- **Answer:** What was the question? What did you find? What would you do with one more week?
- **Avoid:** new results or new citations.
- **Review box:** at the end of the section.

### Appendix A: Use of AI Tools
- **Answer:** Which tools did you use, for what, and how did you check the output?
- **Avoid:** statements that are not true yet. The draft says that you rewrote the AI text and read every cited source. Do both before you submit, or change the statement.
- **Review box:** at the start of the appendix. Check your module's policy too.

## 3. A pattern for paragraphs

Most results and discussion paragraphs work in three steps:

1. **Claim:** the point, in one sentence.
2. **Evidence:** a number, figure, table or citation.
3. **Interpretation:** what the evidence means, and how sure you are.

A neutral example, from a different topic:

> *(Claim)* The new bus timetable reduced waiting times. *(Evidence)* The mean wait fell from 11 to 7 minutes over four weeks (Table 2). *(Interpretation)* The drop is larger than the usual week-to-week change of about 1 minute, so chance is an unlikely explanation. The school holidays may still explain part of it.

To test a paragraph, read only its first sentence. If you cannot tell what the point is, rewrite that sentence.

## 4. Style rules

- **Tense:** past for what you did ("I trained"), present for what is always true or what the report shows ("Table 3 shows").
- **"I" or "we":** choose one. The draft mostly uses "we", but Appendix A uses "I". For individual work "I" is honest and clear, unless your brief asks for something else.
- **Certainty:** match the word to the evidence. Use "shows" for a measured result, "suggests" for a likely reading and "may" for a guess.
- **Terms:** define each term and abbreviation at first use, then always use the same word for it.
- **Numbers:** give scores to three decimals and with their spread, as in the tables. Say "points" for a difference between two scores, and do not start a sentence with a numeral.
- **Captions:** a reader should understand a figure or table from its caption alone. Say what is shown, on which data, and what the symbols mean.
- **Sentences:** one idea each. Cut words such as "very", "clearly" and "obviously".
- **Spelling:** British English throughout ("centred", "normalise").

## 5. LaTeX recipes

**Cite a source.** Add the entry to [`references.bib`](references.bib), then use its key:

```latex
Stamatatos~\cite{stamatatos2009survey} surveys ...
```

**Refer to a section, figure, table or equation.** Use its label and never type the number:

```latex
Section~\ref{sec:method}, Figure~\ref{fig:recall}, Table~\ref{tab:ablation}, Equation~\eqref{eq:centring}
```

**Use a result.** Every score is a macro in `results.tex`, which is generated, so do not edit it. The `{}` keeps the space after the number:

```latex
The full model scores \ResEMean{} $\pm$ \ResEStd{}, against \ResBMean{} for the baseline.
```

**Add a figure.** Save it as a PDF in `figures/`. The caption goes below:

```latex
\begin{figure}[htbp]
  \centering
  \includegraphics[width=\linewidth]{my_figure.pdf}
  \caption{What is shown, and on which data.}
  \label{fig:my-figure}
\end{figure}
```

**Add a table.** The caption goes above:

```latex
\begin{table}[htbp]
  \centering
  \caption{What is shown, and on which data.}
  \label{tab:my-table}
  \begin{tabular}{lc}
    \toprule
    Name & Score \\
    \midrule
    First row & 1 \\
    \bottomrule
  \end{tabular}
\end{table}
```

**Rebuild the PDF** from the repository root:

```bash
uv run python scripts/export_results.py    # only needed after re-running the notebook
cd report && tectonic main.tex
```

**See the version you will submit.** Change `\reviewtrue` to `\reviewfalse` near the top of `main.tex` and rebuild. This hides the orange boxes and the blue colour, but the AI-drafted words stay in the text. Rewrite them first.

## 6. Before you submit

Work through the **Before submission** list in the [README](../README.md#using-ai-to-learn-not-to-do-it-for-me). Then make these last checks on the PDF:

- [ ] Your name, student number and module code are on page 1.
- [ ] Every figure and table is mentioned in the text.
- [ ] You have read the report aloud once from start to finish.
- [ ] You can explain every sentence and equation without notes.
