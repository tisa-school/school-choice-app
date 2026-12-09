"""Read-only catalogue audit. Candidates need review; shared words are not proof of a gap.

Usage: python scripts/audit_ui_catalogues.py [--list] [--locale fr]
This reads only committed interface dictionaries, never database or account records.
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'content' / 'locales'


def candidates(english, translated):
    for key, source in english.items():
        if translated.get(key) != source:
            continue
        # Avoid protocol constants and untranslated single-word cognates/brand names.
        natural = re.sub(r'\{value\d+\}', '', source)
        if ' ' not in natural or len(re.findall(r'\b[A-Za-z]{2,}\b', natural)) < 2:
            continue
        if source.startswith(('/', '%', '^', 'default-src ', 'attachment;', 'inline;', 'text/', 'private/')):
            continue
        if source in {'Unicorn School', 'TK-ZONE', 'TK-Zone', 'LISBOA · TK-ZONE', 'Europe/Lisbon'}:
            continue
        yield key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--list', action='store_true', help='Show the source phrases needing review.')
    parser.add_argument('--locale', choices=sorted(p.stem for p in ROOT.glob('*.json') if p.stem != 'en'))
    args = parser.parse_args()
    english = json.loads((ROOT / 'en.json').read_text())
    for path in sorted(ROOT.glob('*.json')):
        if path.stem == 'en' or (args.locale and args.locale != path.stem):
            continue
        translated = json.loads(path.read_text())
        pending = list(candidates(english, translated))
        print(f'{path.stem}: {len(pending)} unchanged multiword English candidates')
        if args.list:
            for key in pending:
                print(f'  {key}')


if __name__ == '__main__':
    main()
