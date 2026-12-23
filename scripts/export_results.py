"""Turn results/metrics.json (written by the notebook) into LaTeX macros for the report.

Usage (from the repository root):
    uv run python scripts/export_results.py

Writes report/results.tex and updates the marked README results block. Every measured result in report/main.tex comes from these macros,
so after re-running the notebook you only need to re-run this script and rebuild the PDF.
"""

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
METRICS = ROOT / 'results' / 'metrics.json'
OUT = ROOT / 'report' / 'results.tex'


def f3(x):
    """Format a score with three decimals."""
    return f'{x:.3f}'


def tex_escape(s):
    return str(s).replace('_', r'\_')


def update_summary(metrics):
    """Refresh the measured comparison without changing the student's interpretation."""
    path = ROOT / 'README.md'
    before, start, rest = path.read_text().partition('<!-- results:start -->')
    _, end, after = rest.partition('<!-- results:end -->')
    if not start or not end:
        raise ValueError('README.md needs both result markers')
    cv = metrics['cv']
    rows = [
        ('B_tfidf_svm', 'Word TF-IDF + linear SVM'),
        ('C_tfidf_svm_assign', 'Same margins + assignment'),
        ('D_pcka_no_pool', 'PCKA on competition data'),
        ('E_pcka_full', 'PCKA with external classifiers'),
    ]
    lines = [
        f"**{f3(cv['E_pcka_full']['mean'])} mean balanced accuracy** across five prompt-grouped folds "
        f"on {metrics['data']['n_train']:,} passages from {metrics['data']['n_models']} models. "
        "The spread is the standard deviation across folds.",
        "",
        "| Row | Method | Mean ± SD |",
        "| --- | --- | ---: |",
        f"| A | Uniform guessing (expected) | {f3(cv['A_chance'])} |",
    ]
    for key, name in rows:
        scores = cv[key]
        lines.append(f"| {key[0]} | {name} | {f3(scores['mean'])} ± {f3(scores['std'])} |")
    log = metrics['development_log_unreproduced']
    lines.extend([
        "",
        f"The earlier starter ({f3(log['starter'])}) and pairwise variant ({f3(log['pairwise'])}) "
        "are development notes only. Neither was reproduced here.",
    ])
    path.write_text(before + start + '\n' + '\n'.join(lines) + '\n' + end + after)


def main():
    m = json.loads(METRICS.read_text())
    cv, data = m['cv'], m['data']
    if not cv['E_pcka_full']['used_pool']:
        raise SystemExit('This report requires the external pool. Restore it and run the notebook again.')
    pool = m['pool']
    history = m['development_log_unreproduced']
    b, c, d, e = [cv[key]['mean'] for key in
                  ('B_tfidf_svm', 'C_tfidf_svm_assign', 'D_pcka_no_pool', 'E_pcka_full')]

    def count(x):
        return f'{x:,}'.replace(',', '{,}')

    macros = {
        'PoolRows': count(pool['rows']),
        'LexRows': count(pool['lex_rows']),
        'StyleRows': count(pool['style_rows']),
        'Matches': pool['exact_train_matches'],
        'Examples': data['n_test_example_rows'],
        'IncompleteSize': min(map(int, data['prompt_size_counts'])),
        'Goal': f3(m['goal']),
        'Gap': f3(m['goal'] - e),
        'GainAssign': f3(c - b),
        'GainViews': f3(d - c),
        'GainPool': f3(e - d),
        'Starter': f3(history['starter']),
        'Pairwise': f3(history['pairwise']),
        'TreesLog': '--'.join(map(f3, history['tree_stacking_range'])),
        'PanelsLog': r' $\to$ '.join(map(f3, history['extra_panels_before_after'])),
        # data
        'NTrain': f"{data['n_train']:,}".replace(',', '{,}'),
        'NModels': data['n_models'],
        'NPrompts': data['n_prompts'],
        'PerModelMin': data['passages_per_model_min'],
        'PerModelMax': data['passages_per_model_max'],
        'PromptsAllModels': data['prompts_answered_by_all_models'],
        'MaxAnswersPerPrompt': data['max_answers_by_one_model_to_one_prompt'],
        'WordsMedian': f"{data['words_median']:.0f}",
        'WordsPFive': f"{data['words_p05']:.0f}",
        'WordsPNinetyFive': f"{data['words_p95']:.0f}",
        'Chance': f3(cv['A_chance']),
        'NStyle': m['n_style_features'],
        # cross-validation
        'BMean': f3(cv['B_tfidf_svm']['mean']), 'BStd': f3(cv['B_tfidf_svm']['std']),
        'CMean': f3(cv['C_tfidf_svm_assign']['mean']), 'CStd': f3(cv['C_tfidf_svm_assign']['std']),
        'DMean': f3(cv['D_pcka_no_pool']['mean']), 'DStd': f3(cv['D_pcka_no_pool']['std']),
        'EMean': f3(cv['E_pcka_full']['mean']), 'EStd': f3(cv['E_pcka_full']['std']),
        'EMin': f3(min(cv['E_pcka_full']['folds'])), 'EMax': f3(max(cv['E_pcka_full']['folds'])),
        # prompt recovery
        'Purity': f3(m['prompt_recovery']['purity']),
        'NClusters': m['prompt_recovery']['n_clusters'],
    }
    rec = m['per_model_recall']['pcka']
    ranked = sorted(rec.items(), key=lambda kv: kv[1])
    macros['WorstModel'], macros['WorstRecall'] = tex_escape(ranked[0][0]), f3(ranked[0][1])
    macros['BestModel'], macros['BestRecall'] = tex_escape(ranked[-1][0]), f3(ranked[-1][1])
    macros['NRecallAboveNinety'] = sum(v >= 0.9 for v in rec.values())
    macros['NRecallBelowSixty'] = sum(v < 0.6 for v in rec.values())

    # A descriptive counterfactual on pooled out-of-fold counts. The average
    # over classes here can differ slightly from an average over CV folds.
    classes = m['confusion']['classes']
    cm = m['confusion']['counts']
    assert len(cm) == len(classes) == data['n_models']
    for label, row in zip(classes, cm):
        assert len(row) == len(classes) and sum(row) == data['class_counts'][label]
        assert round(row[classes.index(label)] / sum(row), 4) == rec[label]

    groups = {
        'Fable': ['claude-fable-5', 'glm-5.3', 'glm-5.3-flash'],
        'Gemini': ['gemini-3.6-flash', 'gemini-3.7-flash', 'gemini-3.8-flash'],
        'GPT': ['gpt-5.6-luna', 'gpt-5.6-sol', 'gpt-5.6-terra'],
    }
    pooled = sum(row[i] / sum(row) for i, row in enumerate(cm)) / len(cm)
    macros['Pooled'] = f3(pooled)
    corrected = pooled
    for name, members in groups.items():
        indices = [classes.index(label) for label in members]
        swaps = [sum(cm[i][j] for j in indices if i != j) for i in indices]
        errors = sum(sum(cm[i]) - cm[i][i] for i in indices)
        macros[name + 'Swaps'] = sum(swaps)
        macros[name + 'Errors'] = errors
        corrected += sum(n / sum(cm[i]) for i, n in zip(indices, swaps)) / len(cm)
    macros['Corrected'] = f3(corrected)
    macros['AllErrors'] = sum(sum(row) - row[i] for i, row in enumerate(cm))
    macros['AllSwaps'] = sum(macros[name + 'Swaps'] for name in groups)
    for name, label in [('Luna', 'gpt-5.6-luna'), ('Sol', 'gpt-5.6-sol'),
                        ('Terra', 'gpt-5.6-terra'), ('FlashSix', 'gemini-3.6-flash'),
                        ('FlashSeven', 'gemini-3.7-flash'), ('FlashEight', 'gemini-3.8-flash'),
                        ('Fable', 'claude-fable-5'), ('GLMFlash', 'glm-5.3-flash')]:
        suffix = '' if name.startswith('Flash') else 'Recall'
        macros[name + suffix] = f3(rec[label])

    lines = ['% Generated by scripts/export_results.py from results/metrics.json -- do not edit by hand.']
    lines += [rf'\newcommand{{\Res{k}}}{{{v}}}' for k, v in macros.items()]

    # Complete tables (header + rows), so every '&' sits inside its own tabular
    # (editors' live previews expand these macros out of context otherwise).
    def table(name, spec, header, rows):
        body = '\n'.join(rows)
        lines.append(rf'\newcommand{{\Res{name}Table}}{{\begin{{tabular}}{{{spec}}}' + '\n\\toprule\n'
                     + header + r' \\' + '\n\\midrule\n' + body + '\n\\bottomrule\n\\end{tabular}}')

    # each pool model alone on train.csv
    table('Pool', 'lcc', r'Pool model & Argmax & Assignment with known prompts',
          [rf'\texttt{{{k}}} & {f3(v["argmax"])} & {f3(v["assign_true_prompts"])} \\'
           for k, v in m['pool_models_alone'].items()])

    # per-fold scores of every row of the ablation
    table('Fold', 'lcccccc', r'Row & Fold 1 & Fold 2 & Fold 3 & Fold 4 & Fold 5 & Mean $\pm$ std',
          [name + ' & ' + ' & '.join(f3(x) for x in cv[key]['folds']) + rf' & {f3(cv[key]["mean"])} $\pm$ {f3(cv[key]["std"])} \\'
           for key, name in [('B_tfidf_svm', 'B'), ('C_tfidf_svm_assign', 'C'), ('D_pcka_no_pool', 'D'), ('E_pcka_full', 'E')]])

    # per-model recall, baseline vs PCKA, sorted by PCKA recall
    base = m['per_model_recall']['baseline']
    table('Recall', 'lcc', r'Model & Baseline & \pcka{}',
          [rf'\texttt{{{k}}} & {f3(base[k])} & {f3(v)} \\' for k, v in sorted(rec.items(), key=lambda kv: -kv[1])])

    # most frequent confusions
    table('Confusion', 'llc', r'True & Predicted & Rate',
          [rf'\texttt{{{c["true"]}}} & \texttt{{{c["pred"]}}} & {f3(c["rate"])} \\' for c in m['top_confusions'][:8]])

    OUT.write_text('\n'.join(lines) + '\n')
    update_summary(m)
    print(f'Wrote {OUT.relative_to(ROOT)} ({len(macros)} macros)')


if __name__ == '__main__':
    main()
