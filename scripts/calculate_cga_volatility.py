"""Step 7: approved conversation-level volatility only; no group comparisons."""
import csv
import hashlib
import json
import math
import platform
import statistics
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/processed/cga_scored.csv'
OUTPUT = ROOT / 'data/processed/cga_volatility.csv'
REPORT = ROOT / '.docs/step_7_volatility.md'
METRICS = ('population_sd', 'range', 'mean_absolute_change', 'maximum_shift')
SIGNALS = {'sentiment': 'polarity', 'anger': 'anger_score'}


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def read_csv(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def volatility(values):
    if len(values) < 2:
        raise ValueError('Fewer than two scored turns: user decision required.')
    changes = [abs(b-a) for a, b in zip(values, values[1:])]
    return dict(zip(METRICS, (statistics.pstdev(values), max(values)-min(values),
                              statistics.mean(changes), max(changes))))


def main():
    if OUTPUT.exists():
        raise SystemExit('Output already exists; refusing to overwrite it.')
    csv.field_size_limit(10_000_000)
    before = sha(SOURCE)
    step6 = json.loads((ROOT / '.docs/step_6_run.json').read_text(encoding='utf-8'))
    assert before == step6['output_sha256'], 'Scored input differs from verified Step 6 output.'
    rows = read_csv(SOURCE)
    groups = defaultdict(list)
    for row in rows:
        groups[row['conversation_id']].append(row)
    valid_groups = {}
    insufficient = []
    for cid, turns in groups.items():
        # Validate order without sorting or otherwise changing it.
        assert [int(r['turn_number']) for r in turns] == list(range(1, len(turns)+1)), cid
        assert len({r['label'] for r in turns}) == 1, cid
        valid = []
        for r in turns:
            missing = [r[k] == '' for k in SIGNALS.values()]
            assert missing[0] == missing[1], f'Inconsistent missing scores: {r["utterance_id"]}'
            assert r['is_empty'] == str(missing[0]), f'Inconsistent empty flag: {r["utterance_id"]}'
            if not missing[0]:
                assert all(math.isfinite(float(r[k])) for k in SIGNALS.values())
                valid.append(r)
        valid_groups[cid] = valid
        if len(valid) < 2:
            insufficient.append((cid, len(turns), len(valid)))
    if insufficient:
        details = '\n'.join(f'- {c}: {n} total turns; {s} scored turns.' for c, n, s in insufficient)
        REPORT.write_text('# Step 7: stopped before calculation\n\n'
                          'These conversations have fewer than two scored turns:\n\n'+details+
                          '\n\nNo volatility output was created. No conversations were excluded or replaced.\n'
                          '\n## Short summary\n\nA user decision is required before continuing.\n', encoding='utf-8')
        raise SystemExit(details)

    # Known-answer checks, including the mandatory short-trajectory guard.
    expected = (math.sqrt(14/9), 3, 2.5, 3)
    assert all(math.isclose(v, e, abs_tol=1e-12) for v, e in zip(volatility([0, 2, -1]).values(), expected))
    assert all(v == 0 for v in volatility([.4, .4, .4]).values())
    assert volatility([-1, 1]) == dict(zip(METRICS, (1, 2, 2, 2)))
    try:
        volatility([.4])
    except ValueError:
        pass
    else:
        raise AssertionError('Short-trajectory guard failed.')

    output = []
    bridged_gaps = 0
    for cid, turns in groups.items():
        valid = valid_groups[cid]
        bridged_gaps += sum(int(b['turn_number'])-int(a['turn_number']) > 1
                            for a, b in zip(valid, valid[1:]))
        result = dict(conversation_id=cid, label=turns[0]['label'], total_turns=len(turns),
                      scored_turns=len(valid), empty_turns=len(turns)-len(valid),
                      truncated_turns=sum(r['truncated'] == 'True' for r in turns))
        for signal, column in SIGNALS.items():
            result.update({f'{signal}_{k}': v for k, v in
                           volatility([float(r[column]) for r in valid]).items()})
        output.append(result)
    with OUTPUT.open('x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)

    # Independent NumPy calculations from source scores, compared to serialized output.
    saved = read_csv(OUTPUT)
    assert [r['conversation_id'] for r in saved] == list(groups)
    checked = 0
    for row in saved:
        cid = row['conversation_id']
        turns, valid = groups[cid], valid_groups[cid]
        assert row['label'] == turns[0]['label']
        for key, value in {'total_turns': len(turns), 'scored_turns': len(valid),
                           'empty_turns': len(turns)-len(valid),
                           'truncated_turns': sum(r['truncated']=='True' for r in turns)}.items():
            assert int(row[key]) == value
        for signal, column in SIGNALS.items():
            x = np.array([float(r[column]) for r in valid], dtype=np.float64)
            delta = np.abs(np.diff(x))
            reference = (np.std(x, ddof=0), np.ptp(x), np.mean(delta), np.max(delta))
            for metric, value in zip(METRICS, reference):
                actual = float(row[f'{signal}_{metric}'])
                assert math.isfinite(actual) and actual >= 0
                assert math.isclose(actual, float(value), rel_tol=1e-12, abs_tol=1e-12), (cid, signal, metric)
                checked += 1
    assert sha(SOURCE) == before
    scored = sum(len(v) for v in valid_groups.values())
    meta = dict(step=7, completed_utc=datetime.now(timezone.utc).isoformat(),
                input=SOURCE.relative_to(ROOT).as_posix(), output=OUTPUT.relative_to(ROOT).as_posix(),
                input_sha256_before=before, input_sha256_after=sha(SOURCE), output_sha256=sha(OUTPUT),
                script_sha256=sha(Path(__file__)), python=platform.python_version(), numpy=np.__version__,
                conversations=len(groups), input_turns=len(rows), scored_turns=scored,
                excluded_empty_turns=len(rows)-scored, truncated_scored_turns=sum(r['truncated']=='True' for r in rows),
                conversations_excluded=0, fewer_than_two_scored=0, bridged_gaps=bridged_gaps,
                minimum_scored_turns=min(map(len, valid_groups.values())), verified_values=checked,
                formulas=dict(population_sd='sqrt(sum((x_i-mean(x))^2)/n)', range='max(x)-min(x)',
                              mean_absolute_change='sum(abs(x_i-x_(i-1)))/(n-1)',
                              maximum_shift='max(abs(x_i-x_(i-1)))'),
                rules='All turns including attacks; existing order; omit empty/unscored turns and bridge gaps; stop below 2 scored turns',
                random_seed='not applicable; no sampling or stochastic calculations',
                validation=dict(status='PASS', comparison='NumPy independently recomputed from source trajectories against CSV read-back',
                                relative_tolerance=1e-12, absolute_tolerance=1e-12,
                                known_answer_checks='nonmonotonic, constant, two-turn, and short-trajectory stop',
                                input_unchanged=True, order_ids_labels_counts_preserved=True))
    (ROOT / '.docs/step_7_run.json').write_text(json.dumps(meta, indent=2)+'\n', encoding='utf-8')
    REPORT.write_text(f'''# Step 7: Full CGA emotional volatility

## Results and scope

Calculated eight values for each of **{len(groups):,} conversations**: four measures
for sentiment polarity and the same four for anger intensity. Saved one row per
conversation in `data/processed/cga_volatility.csv`.

- Input: {len(rows):,} turns from the verified Step 6 output.
- Scored turns used: {scored:,}.
- Empty/unscored turns omitted from trajectories: {len(rows)-scored:,}; source rows retained unchanged.
- Truncated-input scores retained: {meta['truncated_scored_turns']:,}.
- Conversations excluded: 0. All have at least {meta['minimum_scored_turns']} scored turns.
- Consecutive scored pairs bridging empty-turn gaps: {bridged_gaps}.
- Calculated and independently verified values: **{checked:,}**.

No models were rerun. No stable-versus-derailed comparisons, group summaries,
statistical tests, or additional volatility measures were calculated.

## Approved methodology

The user's Step 7 approval applies the prototype formulas to the full dataset.
All turns, including personal-attack turns, are included when scored. Existing
turn order is validated and preserved without sorting. Empty/unscored turns are
skipped, connecting consecutive scored turns. There is no interpolation, clipping,
time weighting, speaker separation, or extra conversation-length adjustment.
The script stops before calculation if any conversation has fewer than two scored turns.

For an ordered scored trajectory x_1,...,x_n with mean mu:

| Measure | Formula |
| --- | --- |
| Population standard deviation | sqrt(sum((x_i - mu)^2) / n) |
| Range | max(x) - min(x) |
| Mean absolute consecutive change | sum(abs(x_i - x_(i-1)), i=2,...,n) / (n - 1) |
| Maximum absolute consecutive change | max(abs(x_i - x_(i-1)), i=2,...,n) |

Sentiment uses Step 6 `polarity`; anger uses Step 6 `anger_score`.
Model revisions and score-generation details remain recorded in `step_6_run.json`.
No rounding is applied before saving the volatility values.

## Verification and execution

Python {meta['python']}; Python `statistics.pstdev` for population SD.
Independent NumPy {meta['numpy']} verification used `std(ddof=0)`, `ptp`, and
absolute consecutive differences. All {checked:,} saved values matched with
relative and absolute tolerances of 1e-12. Known-answer checks covered changing,
constant and two-turn trajectories, plus the fewer-than-two stop guard.

Verified conversation IDs, labels, counts, and output conversation order.
The input matches the Step 6 checksum and is unchanged after this run.
Execution is deterministic; no random sampling or random seed is involved.

## Limitations

These measures describe changes in model scores, not verified human emotions.
Sarcasm errors and anger-score calibration limits carry over from scoring.
The {meta['truncated_scored_turns']} truncated-input scores cover only the beginnings of those comments.
Bridging empty turns means some consecutive scored pairs are not adjacent original comments.
Conversation length can affect range and maximum shift. Sentiment and anger use
different scales. Absolute changes measure size, not whether emotion rises or falls.
Changes can be between different speakers. Including attack turns does not establish
that these measures predict attacks before they occur. No group-level conclusions
are made in this step.

## Files and reproduction

- `scripts/calculate_cga_volatility.py`: calculation, input checks and independent verification.
- `data/processed/cga_volatility.csv`: IDs, labels, four turn-count fields, and eight volatility columns.
- `.docs/step_7_run.json`: formulas, approved rules, versions, hashes, counts and verification results.
- `.docs/step_7_volatility.md`: this report.

Reproduce from the project root:
`.\\.venv\\Scripts\\python.exe scripts/calculate_cga_volatility.py`.
The script refuses to overwrite an existing result file.

## Short plain-language summary

Each conversation now has four measurements of sentiment variation and four of
anger variation. All {len(groups):,} conversations were retained, and all {checked:,}
numbers passed independent checks. The scored comments were not changed.
Comparing stable and derailed conversations is left for a later requested step.
''', encoding='utf-8')
    print(json.dumps({k: meta[k] for k in ('conversations', 'scored_turns', 'excluded_empty_turns',
                                         'minimum_scored_turns', 'bridged_gaps', 'verified_values')}))
    print('Step 7 complete; all checks passed. No group comparisons performed.')


if __name__ == '__main__':
    main()
