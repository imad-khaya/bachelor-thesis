"""Step 2A: read-only, comment-level ordering assessment of CGA-WIKI."""

from collections import Counter, defaultdict
import csv
import hashlib
import json
import math

from inspect_cga import DATA, ROOT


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
    reasons = Counter(reason for r in results.values() for reason in r['reasons'])
    ties = Counter()
    tied_comments = Counter()
    for result in results.values():
        ties.update(result['ties'])
        tied_comments.update(result['tied_comments'])
    after = hashes()
    assert before == after, 'Raw files changed during assessment'
    docs = ROOT / '.docs'
    with (docs / 'step_2a_ordering_quality.csv').open('w', encoding='utf-8', newline='') as output:
        writer = csv.writer(output)
        writer.writerow(['conversation_id', 'annotation_year', 'conversation_has_personal_attack',
                         'status', 'comment_count', 'reasons', 'resolved_tie_groups',
                         'ambiguous_tie_groups', 'cyclic_tie_groups'])
        for cid, result in results.items():
            meta = conversations[cid]
            writer.writerow([cid, meta['annotation_year'], meta['conversation_has_personal_attack'],
                             result['status'], result['comment_count'], ';'.join(result['reasons']),
                             *[result['ties'].get(k, 0) for k in ['unique', 'ambiguous', 'cyclic']]])
    lines = ['# Step 2A: Conversation ordering quality', '', '## Scope and classification rule', '',
             'Only actual comments are assessed. Section headers remain in the raw files and are consulted solely to recognize reply targets that are known headers. No conversation is modified, removed, or exported as preprocessed data.', '',
             'Timestamps are the primary signal. For each group of comments sharing one timestamp, directed parent-to-reply edges must imply a unique topological order: at every removal step exactly one node may have no remaining predecessor. Choosing an arbitrary ID or file-order tie-break is not allowed. A cycle is inconsistent; multiple valid orders are ambiguous. Replies to earlier timestamps do not distinguish siblings at the same timestamp.', '',
             'RELIABLE means all timestamps are valid, every tie has a unique reply-implied order, and no comment-level relationship is missing, self-referential, cross-conversation, or timestamp-inverted. Otherwise the conversation is QUESTIONABLE. Null parents and links to known headers in the same conversation are accepted. A missing conversation root is not separately penalized unless a comment references that missing record.', '',
             'This is a conservative operational definition, not independent verification of historical chronology. In particular, an absent reply target is treated as questionable even if the remaining timestamps are distinct. No attack labels, emotion scores, or verification flags are used to decide ordering quality.', '',
             '## Counts', '', '| Classification | Stable | Derailed | Total |', '| --- | ---: | ---: | ---: |']
    for status in ['RELIABLE', 'QUESTIONABLE']:
        a, b = counts[status, False], counts[status, True]
        lines.append(f'| {status} | {a:,} | {b:,} | {a+b:,} |')
    lines += ['', f'Total: {len(results):,} conversations, {sum(len(x) for x in grouped.values()):,} comments. '
              f'{sum(r["is_header"] for r in all_rows.values()):,} header records excluded from assessment.', '',
              '## Questionable reasons', '', 'Counts are conversations with each reason; reasons overlap.', '',
              '| Reason | Conversations |', '| --- | ---: |']
    for reason in ['missing_reply_target', 'ambiguous_tie', 'self_reply', 'reply_before_parent',
                   'cyclic_tie', 'cross_conversation_reply', 'invalid_timestamp', 'no_comments']:
        lines.append(f'| {reason} | {reasons[reason]:,} |')
    lines += ['', 'Unlike Step 1, these checks exclude headers: there are no timestamp inversions between an actual comment and its actual comment parent. Header-related timestamps and links explain why the earlier all-record inspection reported more ordering problems. Missing-target counts here count affected conversations, not individual links.']
    lines += ['', '## Timestamp ties', '',
              'A tie group is two or more comments in one conversation with exactly the same timestamp. Counts below are groups, not pairs. A locally resolved tie can occur in an otherwise questionable conversation.', '',
              '| Tie outcome | Tie groups | Comments in those groups |', '| --- | ---: | ---: |']
    for outcome in ['unique', 'ambiguous', 'cyclic']:
        lines.append(f'| {outcome} | {ties[outcome]:,} | {tied_comments[outcome]:,} |')
    with_ties = sum(bool(r['ties']) for r in results.values())
    all_resolved = sum(bool(r['ties']) and not r['ties'].get('ambiguous') and not r['ties'].get('cyclic') for r in results.values())
    lines += ['', f'Conversations with ties: {with_ties:,}; with all ties resolved locally: {all_resolved:,}; with at least one unresolved tie: {with_ties-all_resolved:,}.', '',
              f'Accepted comment-to-header links: {sum(r["expected_header_links"] for r in results.values()):,}. Header timestamps and header reply links do not affect classification.', '',
              '## Five example questionable conversations', '',
              'Examples are selected to cover different reasons where possible, choosing the shortest available conversation for each reason. Tables show every actual comment. Rows use timestamp order with ID only as a display tie-break; this does not resolve ties or define an analysis order. Times are Unix seconds.']
    selected = []
    for reason in ['ambiguous_tie', 'reply_before_parent', 'missing_reply_target', 'self_reply', 'cyclic_tie', *sorted(reasons)]:
        candidates = [cid for cid, r in results.items() if reason in r['reasons'] and cid not in selected]
        if candidates and len(selected) < 5:
            selected.append(min(candidates, key=lambda cid: (len(grouped[cid]), cid)))
    for cid in selected:
        result, meta = results[cid], conversations[cid]
        lines += ['', f'### {cid}', '', f'Round: {meta["annotation_year"]}; outcome: '
                  f'{"derailed" if meta["conversation_has_personal_attack"] else "stable"}. '
                  f'Reasons: {", ".join(result["reasons"])}.', '',
                  '| Comment ID | Timestamp | Reply target |', '| --- | ---: | --- |']
        for row in sorted(grouped[cid], key=lambda r: (r['timestamp'], r['id'])):
            lines.append(f'| {row["id"]} | {row["timestamp"]} | {row["reply-to"]} |')
        lines += ['', *['- ' + item for item in result['evidence']]]
    reliable = sum(r['status'] == 'RELIABLE' for r in results.values())
    lines += ['', '## Recommendation (not applied)', '',
              'For a simple prototype, retain only conversations classified RELIABLE under this rule and exclude QUESTIONABLE conversations as whole conversations. Within retained conversations, use ascending timestamps and the unique reply-implied order within ties. Do not repair links or invent a tie-break. This would be a conservative subset, not the full CGA-WIKI population; report the retained label and annotation-round composition when applying the rule. No exclusion has been applied here.', '',
              '## Artifacts and validation', '',
              '- Script: `scripts/assess_cga_ordering.py` (Python standard library).',
              '- Per-conversation assessment: `.docs/step_2a_ordering_quality.csv`; retains annotation_year and supplied outcome labels. This is an audit table, not a processed conversation dataset.',
              '- Reproduce: `python scripts/assess_cga_ordering.py`.',
              '- SHA-256 hashes of all eight extracted raw files matched before and after assessment.', '',
              '## Short summary', '',
              f'We checked the order of actual comments in all {len(results):,} CGA-WIKI conversations, ignoring section headings. Under the stated conservative checks, {reliable:,} conversations have a reconstructable order and {len(results)-reliable:,} have ambiguous or inconsistent ordering.', '',
              f'Reply links resolved {ties["unique"]:,} groups of tied timestamps. Another {ties["ambiguous"]+ties["cyclic"]:,} tie groups remained unresolved. The observed problems are missing reply targets, ambiguous ties and self-replies. No comment-to-comment timestamp inversions were found after ignoring headers.', '',
              'For the later prototype, we recommend using only the reliable group and documenting the resulting subset. That rule has not been applied: all original conversations and files remain unchanged. No emotion models, volatility calculations or preprocessing were run.']
    report = docs / 'step_2a_ordering_quality.md'
    report.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(json.dumps(dict(counts={str(k): v for k, v in counts.items()}, reasons=dict(reasons),
                          tie_groups=dict(ties), conversations_with_ties=with_ties,
                          conversations_all_ties_resolved=all_resolved), indent=2))
    print(report)


if __name__ == '__main__':
    main()
