"""Step 8B prerequisite: Review page-clustering metadata.

Checks pair structure, page clusters, and unmatched conversations
to justify the page-clustered inference used in Step 8B.
No statistical tests or score analysis — metadata only.
"""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METADATA = ROOT / 'data/raw/conversations-gone-awry-corpus/conversations.json'
VOLATILITY = ROOT / 'data/processed/cga_volatility.csv'
ORDERING = ROOT / 'data/processed/ordering_quality.csv'


def main():
    raw = json.loads(METADATA.read_text(encoding='utf-8'))
    with VOLATILITY.open(encoding='utf-8', newline='') as f:
        members = [(r['conversation_id'], r['label']) for r in csv.DictReader(f)]
    labels = dict(members)
    assert len(members) == len(labels) == 3342

    with ORDERING.open(encoding='utf-8', newline='') as f:
        ordering = {r['conversation_id']: r for r in csv.DictReader(f)}

    # Check pair structure
    pairs, unmatched, pages = set(), [], defaultdict(list)
    for c, label in members:
        r = raw[c]
        assert label == ('derailed' if r['conversation_has_personal_attack'] else 'stable')
        p = str(r['pair_id'])
        pages[str(r['page_id'])].append(c)
        if p in labels:
            pairs.add(tuple(sorted((c, p))))
        else:
            unmatched.append(c)

    print(f'Conversations: {len(labels)}')
    print(f'  Complete pairs: {len(pairs)} ({len(pairs) * 2} conversations)')
    print(f'  Unmatched: {len(unmatched)} (labels: {dict(Counter(labels[c] for c in unmatched))})')
    print(f'  Pages: {len(pages)}')
    print(f'  Pages with multiple conversations: {sum(1 for v in pages.values() if len(v) > 1)}')


if __name__ == '__main__':
    main()
