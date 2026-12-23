"""Checks for the LaTeX report (report/main.tex).

Run from the repository root:
    uv run python -m unittest discover -s tests -v

Tests that need tectonic / pdftotext / git are skipped when the tool is missing.
"""

import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPORT = ROOT / 'report'
MAIN = REPORT / 'main.tex'
PDF = REPORT / 'main.pdf'
METRICS = json.loads((ROOT / 'results' / 'metrics.json').read_text())


def strip_comments(tex):
    return re.sub(r'(?<!\\)%.*', '', tex)


def read_main():
    return strip_comments(MAIN.read_text())


def count_review(tex):
    """Count \\review{...} boxes (excluding the macro definitions)."""
    return len(re.findall(r'(?<!newcommand\{)\\review\{', tex))


def pdf_text(path):
    return subprocess.run(['pdftotext', '-layout', str(path), '-'],
                          capture_output=True, text=True, check=True).stdout


class SourceTests(unittest.TestCase):
    def test_results_tex_is_up_to_date(self):
        """report/results.tex must equal a fresh export of results/metrics.json."""
        before = (REPORT / 'results.tex').read_text()
        with tempfile.TemporaryDirectory() as tmp:
            # run the exporter on a copy so the working tree is never touched
            fake = pathlib.Path(tmp)
            (fake / 'scripts').mkdir()
            (fake / 'results').mkdir()
            (fake / 'report').mkdir()
            shutil.copy(ROOT / 'scripts' / 'export_results.py', fake / 'scripts')
            shutil.copy(ROOT / 'results' / 'metrics.json', fake / 'results')
            shutil.copy(ROOT / 'README.md', fake)  # the exporter also refreshes the README results block
            subprocess.run([sys.executable, str(fake / 'scripts' / 'export_results.py')],
                           check=True, capture_output=True)
            self.assertEqual(before, (fake / 'report' / 'results.tex').read_text())

    def test_review_mode_stays_on(self):
        tex = read_main()
        self.assertRegex(tex, r'(?m)^\\reviewtrue')
        self.assertNotRegex(tex, r'(?m)^\\reviewfalse')

    def test_every_cite_key_is_in_bib(self):
        tex = read_main()
        keys = set()
        for group in re.findall(r'\\cite[a-z]*(?:\[[^\]]*\])*\{([^}]*)\}', tex):
            keys.update(k.strip() for k in group.split(','))
        bib = set(re.findall(r'@\w+\{([^,\s]+),', (REPORT / 'references.bib').read_text()))
        self.assertTrue(keys, 'no citations found')
        self.assertEqual(sorted(keys - bib), [])

    def test_figures_exist(self):
        tex = read_main()
        files = re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}', tex)
        self.assertTrue(files)
        gp = re.search(r'\\graphicspath\{((?:\{[^}]*\})+)\}', tex)
        dirs = re.findall(r'\{([^}]*)\}', gp.group(1)) if gp else ['']
        for f in files:
            candidates = [REPORT / d / f for d in dirs]
            candidates += [c.with_suffix('.pdf') for c in candidates if not c.suffix]
            self.assertTrue(any(c.exists() for c in candidates), f'missing figure {f}')

    def test_metric_numbers_are_macros_not_literals(self):
        """Numbers that exist in metrics.json must not be typed into the prose."""
        tex = read_main()
        n_train = f"{METRICS['data']['n_train']:,}".replace(',', '{,}')
        self.assertNotIn(n_train, tex)
        cv = METRICS['cv']
        for key in ('D_pcka_no_pool', 'E_pcka_full'):
            literal = f"{cv[key]['mean']:.3f}"
            hits = [l for l in tex.splitlines() if literal in l]
            self.assertEqual(hits, [], f'literal {literal} in main.tex; use the macro')

    def test_macros_used_in_main_are_defined(self):
        used = set(re.findall(r'\\(Res[A-Za-z]+)\b', read_main()))
        defined = set(re.findall(r'\\newcommand\{\\(Res[A-Za-z]+)\}',
                                 (REPORT / 'results.tex').read_text()))
        self.assertEqual(sorted(used - defined), [])

    def test_all_labels_referenced_exist(self):
        tex = read_main()
        labels = set(re.findall(r'\\label\{([^}]*)\}', tex))
        refs = set(re.findall(r'\\(?:ref|eqref|pageref|autoref|cref)\{([^}]*)\}', tex))
        self.assertEqual(sorted(refs - labels), [])

    def test_review_and_aidraft_unchanged_vs_head(self):
        """Edits must not add/remove review boxes or touch AI-drafted text."""
        if not shutil.which('git'):
            self.skipTest('git missing')
        res = subprocess.run(['git', 'show', 'HEAD:report/main.tex'], cwd=ROOT,
                             capture_output=True, text=True)
        if res.returncode:
            self.skipTest('no HEAD version of main.tex')
        old = strip_comments(res.stdout)
        new = read_main()
        self.assertEqual(count_review(old), count_review(new))
        pat = re.compile(r'\\begin\{aidraft\}(.*?)\\end\{aidraft\}', re.S)
        self.assertEqual(pat.findall(old), pat.findall(new))


@unittest.skipUnless(shutil.which('pdftotext'), 'pdftotext missing')
class CommittedPdfTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = pdf_text(PDF)

    def test_pdf_not_older_than_sources(self):
        for src in (MAIN, REPORT / 'results.tex', REPORT / 'references.bib'):
            self.assertGreaterEqual(PDF.stat().st_mtime, src.stat().st_mtime,
                                    f'main.pdf is older than {src.name}; rebuild it')

    def test_no_unresolved_references_or_macros(self):
        self.assertNotIn('??', self.text)
        self.assertNotRegex(self.text, r'\\Res[A-Z]')

    def test_review_banner_present(self):
        self.assertRegex(self.text, r'(?i)review')

    def test_key_numbers_in_pdf(self):
        cv = METRICS['cv']
        for key in ('B_tfidf_svm', 'C_tfidf_svm_assign', 'D_pcka_no_pool', 'E_pcka_full'):
            self.assertIn(f"{cv[key]['mean']:.3f}", self.text)
        self.assertIn(f"{METRICS['data']['n_train']:,}", self.text)

    def test_pdf_matches_source_review_count(self):
        # every \review box is also collected in the checklist (list of todos)
        n = count_review(read_main())
        self.assertGreater(n, 0)
        self.assertGreaterEqual(len(re.findall(r'REVIEW:', self.text)), n)


@unittest.skipUnless(shutil.which('tectonic') and shutil.which('pdftotext'), 'tectonic/pdftotext missing')
class BuildTests(unittest.TestCase):
    def test_clean_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run(['tectonic', '--outdir', tmp, str(MAIN)], cwd=REPORT,
                                 capture_output=True, text=True)
            log = res.stdout + res.stderr
            self.assertEqual(res.returncode, 0, log)
            for bad in ('undefined', 'Undefined', 'Citation', 'multiply defined', 'error:'):
                self.assertNotIn(bad, log, f'"{bad}" in build log:\n{log}')
            text = pdf_text(pathlib.Path(tmp) / 'main.pdf')
            self.assertNotIn('??', text)
            self.assertNotRegex(text, r'\\Res[A-Z]')
            # fresh build and committed PDF agree on the numbers they contain
            nums = lambda t: sorted(set(re.findall(r'\b\d\.\d{3}\b', t)))
            self.assertEqual(nums(text), nums(pdf_text(PDF)))


if __name__ == '__main__':
    unittest.main()
