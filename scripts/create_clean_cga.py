"""Step 2B: export the Step 2A RELIABLE subset without altering comment text."""

from collections import Counter, defaultdict
import csv
import json

from assess_cga_ordering import assess, hashes, tie_order
from inspect_cga import DATA, ROOT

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
    with (ROOT / '.docs' / 'step_2a_ordering_quality.csv').open(encoding='utf-8', newline='') as source:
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
    lines = ['# Step 2B: Clean CGA prototype dataset', '', '## Scope and output', '',
             'Created `data/processed/cga_clean.csv` using exactly the RELIABLE conversation IDs from `.docs/step_2a_ordering_quality.csv`. Section-header records were omitted. All other comments in those conversations were retained, including personal-attack comments. No text cleaning was performed.', '',
             '## Counts', '', '| Measure | Count |', '| --- | ---: |',
             f'| Conversations | {len(selected):,} |', f'| Comments | {len(actual):,} |',
             f'| Stable conversations | {labels["stable"]:,} |',
             f'| Derailed conversations | {labels["derailed"]:,} |',
             '| Missing/null text values | 0 |', f'| Empty strings | {empty:,} |',
             f'| Nonempty whitespace-only strings | {whitespace:,} |', '',
             '| Annotation round | Stable | Derailed |', '| --- | ---: | ---: |']
    for year in ['2018', '2019']:
        lines.append(f'| {year} | {rounds[year, "stable"]:,} | {rounds[year, "derailed"]:,} |')
    lines += ['', '## Fields', '', '| CSV column | Meaning |', '| --- | --- |',
              '| conversation_id | Original conversation identifier |',
              '| utterance_id | Original utterance id |',
              '| turn_number | Sequential integer starting at 1 within each conversation |',
              '| timestamp | Original numeric Unix timestamp |',
              '| text | Exact original comment string |',
              '| annotation_year | Original 2018/2019 annotation round |',
              '| label | stable if conversation_has_personal_attack is false; derailed if true |',
              '| comment_has_personal_attack | Original boolean annotation, serialized as True/False |', '',
              '## Ordering and text preservation', '',
              'Comments use ascending timestamps. Within equal timestamps, the unique parent-before-reply order approved in Step 2A is materialized. No file-position or ID tie-break is used. Conversation blocks are listed by conversation ID; this does not affect within-conversation ordering.', '',
              'Text is copied directly from the source JSON string, including case, punctuation, URLs, markup, leading/trailing whitespace and embedded newlines. CSV quoting is serialization only: UTF-8 and Python csv with newline="" preserve the original values on read-back. No additional conversation or comment filters were applied.', '',
              '## Validation and reproduction', '',
              '- Rechecked that all selected conversations satisfy the unchanged Step 2A assessment.',
              '- Verified all 3,342 selected IDs, per-conversation comment counts, labels and annotation years against Step 2A.',
              '- Read the saved CSV back and compared every field, including every text string, against the intended source values.',
              '- Some text exceeds Python csv\'s default 131,072-character field limit. The script increases the reader limit to the longest retained text; no truncation is performed. Other Python csv consumers must also increase their reader limit (for example, csv.field_size_limit(10_000_000)).',
              '- Verified exact comment-ID membership, no duplicate comments, contiguous turn numbers, nondecreasing timestamps and parent-before-reply order for retained comment links.',
              '- SHA-256 hashes of all eight extracted original CGA files matched before and after export.',
              '- Reproduce with `python scripts/create_clean_cga.py` (Python standard library only).', '',
              '## Short summary', '',
              f'The prototype CSV is ready. It contains {len(selected):,} reliably ordered conversations and {len(actual):,} comments: {labels["stable"]:,} conversations are stable and {labels["derailed"]:,} are derailed. Both annotation rounds are retained.', '',
              f'Section headings were removed, comments were ordered using the Step 2A rules, and turns were numbered from 1 in each conversation. Comment text is unchanged. There are no missing/null text values; {empty:,} empty strings and {whitespace:,} whitespace-only strings were found.', '',
              'The original CGA files remain unchanged. No emotion models or volatility calculations were run.']
    report = ROOT / '.docs' / 'step_2b_clean_cga.md'
    report.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(json.dumps(dict(conversations=len(selected), comments=len(actual), labels=dict(labels),
                          missing_text=0, empty_text=empty, whitespace_only_text=whitespace), indent=2))


if __name__ == '__main__':
    main()
