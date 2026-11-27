"""Step 2A: read-only, comment-level ordering assessment of CGA-WIKI."""

from collections import Counter, defaultdict
import csv
import hashlib
import json
import math

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'raw' / 'conversations-gone-awry-corpus'


def tie_order(rows):
    """Return unique, ambiguous, or cyclic for the induced reply graph."""
    ids = {r['id'] for r in rows}
    children = defaultdict(list)
    degree = dict.fromkeys(ids, 0)
    for row in rows:
        if row['reply-to'] in ids:
            children[row['reply-to']].append(row['id'])
            degree[row['id']] += 1
    ready = [key for key, value in degree.items() if value == 0]
    unique = True
    visited = 0
    while ready:
        if len(ready) != 1:
            unique = False
        node = ready.pop()
        visited += 1
        for child in children[node]:
            degree[child] -= 1
            if degree[child] == 0:
                ready.append(child)
    if visited != len(rows):
        return 'cyclic'
    return 'unique' if unique else 'ambiguous'


def assess(rows, all_rows):
    reasons = set()
    evidence = []
    groups = defaultdict(list)
    expected_headers = 0
    if not rows:
        reasons.add('no_comments')
    for row in rows:
        stamp = row['timestamp']
        valid = type(stamp) in (int, float) and math.isfinite(stamp)
        if valid:
            groups[stamp].append(row)
        else:
            reasons.add('invalid_timestamp')
            evidence.append(f"{row['id']}: missing/invalid timestamp {stamp!r}")
        parent_id = row['reply-to']
        if parent_id is None:
            continue
        parent = all_rows.get(parent_id)
        problem = None
        if parent is None:
            problem = 'missing_reply_target'
        elif parent['conversation_id'] != row['conversation_id']:
            problem = 'cross_conversation_reply'
        elif parent['is_header']:
            expected_headers += 1
            continue
        elif parent_id == row['id']:
            problem = 'self_reply'
        elif valid and type(parent['timestamp']) in (int, float) and math.isfinite(parent['timestamp']):
            if stamp < parent['timestamp']:
                problem = 'reply_before_parent'
        if problem:
            reasons.add(problem)
            evidence.append(f"{problem}: {row['id']} (timestamp={stamp}) -> parent {parent_id}"
                            + (f" (timestamp={parent['timestamp']})" if parent else ' (absent from raw corpus)'))
    ties = Counter()
    tied_comments = Counter()
    for stamp, group in groups.items():
        if len(group) < 2:
            continue
        outcome = tie_order(group)
        ties[outcome] += 1
        tied_comments[outcome] += len(group)
        if outcome != 'unique':
            reasons.add('cyclic_tie' if outcome == 'cyclic' else 'ambiguous_tie')
            evidence.append(f"{outcome} tie at {stamp}: " + ', '.join(r['id'] for r in group))
    return dict(status='QUESTIONABLE' if reasons else 'RELIABLE', reasons=sorted(reasons),
                evidence=evidence, ties=dict(ties), tied_comments=dict(tied_comments),
                expected_header_links=expected_headers, comment_count=len(rows))


def hashes():
    result = {}
    for path in sorted(DATA.iterdir()):
        if path.is_file():
            with path.open('rb') as source:
                result[path.name] = hashlib.file_digest(source, 'sha256').hexdigest()
    return result


def main():
    before = hashes()
    conversations = json.loads((DATA / 'conversations.json').read_text(encoding='utf-8'))
    all_rows = {}
    grouped = defaultdict(list)
    with (DATA / 'utterances.jsonl').open(encoding='utf-8') as source:
        for line in source:
            raw = json.loads(line)
            row = {key: raw[key] for key in ['id', 'conversation_id', 'timestamp', 'reply-to']}
            row['is_header'] = raw['meta']['is_section_header']
            assert row['id'] not in all_rows
            all_rows[row['id']] = row
            if not row['is_header']:
                grouped[row['conversation_id']].append(row)
    results = {cid: assess(grouped[cid], all_rows) for cid in conversations}
    counts = Counter((r['status'], conversations[cid]['conversation_has_personal_attack'])
                     for cid, r in results.items())
    after = hashes()
    assert before == after, 'Raw files changed during assessment'

    # Write per-conversation assessment CSV (used by Step 2B)
    output = ROOT / 'data' / 'processed' / 'ordering_quality.csv'
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['conversation_id', 'annotation_year', 'conversation_has_personal_attack',
                         'status', 'comment_count', 'reasons', 'resolved_tie_groups',
                         'ambiguous_tie_groups', 'cyclic_tie_groups'])
        for cid, result in results.items():
            meta = conversations[cid]
            writer.writerow([cid, meta['annotation_year'], meta['conversation_has_personal_attack'],
                             result['status'], result['comment_count'], ';'.join(result['reasons']),
                             *[result['ties'].get(k, 0) for k in ['unique', 'ambiguous', 'cyclic']]])

    reliable = sum(r['status'] == 'RELIABLE' for r in results.values())
    print(f'Step 2A: {len(results):,} conversations assessed')
    print(f'  RELIABLE: {reliable:,}')
    print(f'  QUESTIONABLE: {len(results) - reliable:,}')
    print(f'  Output: {output}')


if __name__ == '__main__':
    main()
