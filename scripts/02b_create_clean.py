"""Step 2B: export the Step 2A RELIABLE subset without altering comment text."""

from collections import Counter, defaultdict
import csv
import importlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'raw' / 'conversations-gone-awry-corpus'

# Import functions from the renamed Step 2A script
_step2a = importlib.import_module('02a_assess_ordering')
assess = _step2a.assess
hashes = _step2a.hashes
tie_order = _step2a.tie_order

OUTPUT = ROOT / 'data' / 'processed' / 'cga_clean.csv'
FIELDS = ['conversation_id', 'utterance_id', 'turn_number', 'timestamp', 'text',
          'annotation_year', 'label', 'comment_has_personal_attack']


def chronological(rows):
    """Materialize only the unique order permitted by Step 2A."""
    groups = defaultdict(list)
    for row in rows:
        groups[row['timestamp']].append(row)
    ordered = []
    for stamp in sorted(groups):
        group = groups[stamp]
        if len(group) == 1:
            ordered.extend(group)
            continue
        if tie_order(group) != 'unique':
            raise ValueError('Unresolved tie: a new ordering decision would be required')
        remaining = {r['id']: r for r in group}
        while remaining:
            ready = [r for r in remaining.values() if r['reply-to'] not in remaining]
            if len(ready) != 1:
                raise ValueError('Ordering is not unique')
            row = ready[0]
            ordered.append(row)
            del remaining[row['id']]
    return ordered


def main():
    before = hashes()
    with (ROOT / 'data' / 'processed' / 'ordering_quality.csv').open(encoding='utf-8', newline='') as source:
        audit_rows = list(csv.DictReader(source))
    audit = {r['conversation_id']: r for r in audit_rows}
    assert len(audit) == len(audit_rows) == 4188
    selected = {cid for cid, r in audit.items() if r['status'] == 'RELIABLE'}
    assert len(selected) == 3342, 'Unexpected Step 2A selection; stop for review'
    conversations = json.loads((DATA / 'conversations.json').read_text(encoding='utf-8'))
    assert set(audit) == set(conversations)
    all_rows = {}
    grouped = defaultdict(list)
    with (DATA / 'utterances.jsonl').open(encoding='utf-8') as source:
        for line in source:
            raw = json.loads(line)
            row = {key: raw[key] for key in ['id', 'conversation_id', 'timestamp', 'reply-to']}
            row['is_header'] = raw['meta']['is_section_header']
            row['text'] = raw.get('text')
            row['attack'] = raw['meta']['comment_has_personal_attack']
            assert row['id'] not in all_rows
            all_rows[row['id']] = row
            if row['conversation_id'] in selected and not row['is_header']:
                grouped[row['conversation_id']].append(row)
    expected = []
    labels = Counter()
    rounds = Counter()
    empty = whitespace = 0
    for cid in sorted(selected):
        rows, meta = grouped[cid], conversations[cid]
        assert assess(rows, all_rows)['status'] == 'RELIABLE', f'Step 2A no longer agrees: {cid}'
        assert len(rows) == int(audit[cid]['comment_count'])
        assert meta['annotation_year'] == audit[cid]['annotation_year']
        assert str(meta['conversation_has_personal_attack']) == audit[cid]['conversation_has_personal_attack']
        label = 'derailed' if meta['conversation_has_personal_attack'] else 'stable'
        labels[label] += 1
        rounds[meta['annotation_year'], label] += 1
        for number, row in enumerate(chronological(rows), 1):
            if not isinstance(row['text'], str):
                raise ValueError(f"Missing/non-string text in {row['id']}; stop before choosing a CSV representation")
            empty += row['text'] == ''
            whitespace += bool(row['text']) and row['text'].isspace()
            expected.append(dict(zip(FIELDS, [cid, row['id'], number, row['timestamp'], row['text'],
                                             meta['annotation_year'], label, row['attack']])))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT.with_suffix('.csv.part')
    with temporary.open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(expected)
    # Read back the CSV, including embedded newlines/quotes, and compare every field.
    csv.field_size_limit(max(csv.field_size_limit(), max(len(r['text']) for r in expected)))
    with temporary.open(encoding='utf-8', newline='') as source:
        actual = list(csv.DictReader(source))
    assert len(actual) == len(expected)
    assert actual == [{key: str(value) for key, value in row.items()} for row in expected]
    assert {r['utterance_id'] for r in actual} == {r['id'] for rows in grouped.values() for r in rows}
    assert len({r['utterance_id'] for r in actual}) == len(actual)
    exported = defaultdict(list)
    for row in actual:
        exported[row['conversation_id']].append(row)
    assert set(exported) == selected
    for cid, rows in exported.items():
        assert [int(r['turn_number']) for r in rows] == list(range(1, len(rows) + 1))
        stamps = [float(r['timestamp']) for r in rows]
        assert stamps == sorted(stamps)
        positions = {r['utterance_id']: i for i, r in enumerate(rows)}
        for row in rows:
            parent = all_rows[row['utterance_id']]['reply-to']
            if parent in positions:
                assert positions[parent] < positions[row['utterance_id']]
    assert before == hashes(), 'Raw files changed during export'
    temporary.replace(OUTPUT)
    print(f'Step 2B: {len(selected):,} conversations, {len(actual):,} comments')
    print(f'  Stable: {labels["stable"]:,}, Derailed: {labels["derailed"]:,}')
    print(f'  Empty strings: {empty:,}, Whitespace-only: {whitespace:,}')
    print(f'  Output: {OUTPUT}')


if __name__ == '__main__':
    main()
