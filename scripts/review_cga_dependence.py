"""Metadata-only Step 8B dependence review; no statistical tests or score analysis."""
import csv
import hashlib
import json
import platform
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATHS = {'metadata': ROOT/'data/raw/conversations-gone-awry-corpus/conversations.json',
         'membership': ROOT/'data/processed/cga_volatility.csv',
         'ordering_review': ROOT/'.docs/step_2a_ordering_quality.csv'}


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def main():
    hashes = {k: sha(p) for k, p in PATHS.items()}
    raw = json.loads(PATHS['metadata'].read_text(encoding='utf-8'))
    with PATHS['membership'].open(encoding='utf-8', newline='') as f:
        # Only IDs and labels are used, not volatility measurements.
        members = [(r['conversation_id'], r['label']) for r in csv.DictReader(f)]
    labels = dict(members)
    assert len(members) == len(labels) == 3342
    with PATHS['ordering_review'].open(encoding='utf-8', newline='') as f:
        ordering = {r['conversation_id']: r for r in csv.DictReader(f)}
    pairs, unmatched, pages = set(), [], defaultdict(list)
    for c, label in members:
        r = raw[c]
        assert label == ('derailed' if r['conversation_has_personal_attack'] else 'stable')
        assert r['page_id'] is not None
        p = str(r['pair_id'])
        assert p != c and p in raw and str(raw[p]['pair_id']) == c, c
        assert raw[p]['conversation_has_personal_attack'] != r['conversation_has_personal_attack']
        pages[str(r['page_id'])].append(c)
        if p in labels:
            pairs.add(tuple(sorted((c, p))))
        else:
            unmatched.append(c)
    paired_ids = {c for pair in pairs for c in pair}
    assert len(paired_ids) == 2*len(pairs)
    assert paired_ids.isdisjoint(unmatched) and paired_ids | set(unmatched) == set(labels)
    pairs_by_page = Counter()
    cross_page = []
    for a, b in pairs:
        if raw[a]['page_id'] == raw[b]['page_id']:
            pairs_by_page[str(raw[a]['page_id'])] += 1
        else:
            cross_page.append([a,b])
    composition = Counter()
    for ids in pages.values():
        ls = {labels[c] for c in ids}
        composition['both_labels' if len(ls)==2 else next(iter(ls))+'_only'] += 1
    unmatched_pages = {str(raw[c]['page_id']) for c in unmatched}
    partner_reasons = Counter()
    for c in unmatched:
        partner_reasons.update(ordering[str(raw[c]['pair_id'])]['reasons'].split(';'))
    result = dict(
        scope='Metadata structure only; no statistical tests, effect sizes, AUCs, exclusions or score changes',
        conversations=len(labels), labels=dict(Counter(labels.values())),
        all_retained_pair_links_reciprocal=True, all_retained_partners_exist_in_raw=True,
        complete_pairs=len(pairs), paired_conversations=len(paired_ids),
        complete_pair_label_composition=dict(Counter('+'.join(sorted([labels[a],labels[b]])) for a,b in pairs)),
        complete_pairs_by_year=dict(Counter(str(raw[a]['annotation_year']) for a,b in pairs)),
        complete_pairs_same_year=sum(raw[a]['annotation_year']==raw[b]['annotation_year'] for a,b in pairs),
        complete_pairs_same_page=sum(raw[a]['page_id']==raw[b]['page_id'] for a,b in pairs),
        cross_page_complete_pairs=cross_page,
        unmatched_conversations=len(unmatched), unmatched_labels=dict(Counter(labels[c] for c in unmatched)),
        unmatched_year_label=dict(Counter(str(raw[c]['annotation_year'])+'_'+labels[c] for c in unmatched)),
        unmatched_partner_ordering_status=dict(Counter(ordering[str(raw[c]['pair_id'])]['status'] for c in unmatched)),
        unmatched_partner_ordering_reasons_overlapping=dict(partner_reasons),
        unmatched_same_page_as_raw_partner=sum(raw[c]['page_id']==raw[str(raw[c]['pair_id'])]['page_id'] for c in unmatched),
        pages=len(pages), page_conversation_count_distribution=dict(sorted(Counter(map(len,pages.values())).items())),
        page_label_composition=dict(composition),
        conversations_on_multiconversation_pages=sum(len(v) for v in pages.values() if len(v)>1),
        max_conversations_on_page=max(map(len,pages.values())),
        pages_with_complete_pairs=len(pairs_by_page),
        complete_pairs_per_page_distribution=dict(sorted(Counter(pairs_by_page.values()).items())),
        unmatched_pages=len(unmatched_pages),
        unmatched_pages_also_containing_complete_pairs=len(unmatched_pages & set(pairs_by_page)),
        unmatched_conversations_on_pages_with_complete_pairs=sum(str(raw[c]['page_id']) in pairs_by_page for c in unmatched),
        unmatched_on_singleton_pages=sum(len(pages[str(raw[c]['page_id'])])==1 for c in unmatched),
        python=platform.python_version(), input_sha256=hashes,
        input_files={k:p.relative_to(ROOT).as_posix() for k,p in PATHS.items()},
        script_sha256=sha(Path(__file__)))
    assert hashes == {k: sha(p) for k,p in PATHS.items()}
    result['inputs_unchanged'] = True
    (ROOT/'.docs/step_8b_dependence_review.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
