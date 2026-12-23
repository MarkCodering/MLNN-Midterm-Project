"""Write a copy of the notebook without the study prompts, ready to hand in.

Usage (from the repository root):
    uv run python scripts/make_submission.py

Reads the executed working notebook (notebooks/name_that_llm.ipynb) and writes submission/name-that-llm.ipynb.
Only REVIEW quote blocks, `# REVIEW:` comment lines and the marker instructions are
removed. Executable code, saved outputs and the AI-use disclosure are kept.
"""

import ast
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'notebooks' / 'name_that_llm.ipynb'
TARGET = ROOT / 'submission' / 'name-that-llm.ipynb'

AI_NOTE = (
    '### AI assistance\n\n'
    'AI tools helped write the code, comments, documentation cells and analysis cells in this '
    'notebook. See the AI-use statement in the report.'
)


def clean_markdown(text):
    """Drop REVIEW quote blocks and swap the marker instructions for the disclosure."""
    text = re.sub(r'### Review markers.*\Z', lambda _: AI_NOTE, text, flags=re.S)
    text = re.sub(r'^> \*\*REVIEW.*\n?(?:^>.*\n?)*', '', text, flags=re.M)
    return re.sub(r'\n{3,}', '\n\n', text).strip()


def clean_code(text):
    """Drop whole-line REVIEW comments and check that the program is unchanged."""
    cleaned = re.sub(r'^[ \t]*# REVIEW:.*\n?', '', text, flags=re.M)
    if ast.dump(ast.parse(cleaned)) != ast.dump(ast.parse(text)):
        raise ValueError('Removing review comments changed the code')
    return cleaned


def main():
    notebook = json.loads(SOURCE.read_text())
    for cell in notebook['cells']:
        clean = clean_markdown if cell['cell_type'] == 'markdown' else clean_code
        cell['source'] = clean(''.join(cell['source'])).splitlines(keepends=True)
    notebook['cells'] = [cell for cell in notebook['cells'] if cell['source']]
    if 'REVIEW' in json.dumps([cell['source'] for cell in notebook['cells']]):
        raise SystemExit('A REVIEW marker survived. Check its format in the working notebook.')
    TARGET.parent.mkdir(exist_ok=True)
    TARGET.write_text(json.dumps(notebook, indent=1, ensure_ascii=False) + '\n')
    print(f'Wrote {TARGET.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
