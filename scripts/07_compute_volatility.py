"""Step 7: Compute conversation-level volatility metrics.

For each conversation, computes 4 variability measures on sentiment polarity
and anger intensity trajectories. Empty turns are skipped (bridged).

Formulas (for scored trajectory x_1, ..., x_n):
  - population_sd:          sqrt(sum((x_i - mean)^2) / n)
  - range:                  max(x) - min(x)
  - mean_absolute_change:   mean(|x_{i+1} - x_i|)
  - maximum_shift:          max(|x_{i+1} - x_i|)
"""

import csv
import math
import statistics
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/processed/cga_scored.csv'
OUTPUT = ROOT / 'data/processed/cga_volatility.csv'
METRICS = ('population_sd', 'range', 'mean_absolute_change', 'maximum_shift')
SIGNALS = {'sentiment': 'polarity', 'anger': 'anger_score'}


def volatility(values):
    """Compute 4 volatility metrics for a trajectory of at least 2 values."""
    if len(values) < 2:
        raise ValueError('Fewer than two scored turns.')
    changes = [abs(b - a) for a, b in zip(values, values[1:])]
    return dict(zip(METRICS, (statistics.pstdev(values), max(values) - min(values),
                              statistics.mean(changes), max(changes))))


def main():
    if OUTPUT.exists():
        raise SystemExit(f'Output already exists: {OUTPUT}')

    csv.field_size_limit(10_000_000)

    # Known-answer checks
    expected = (math.sqrt(14 / 9), 3, 2.5, 3)
    assert all(math.isclose(v, e, abs_tol=1e-12)
               for v, e in zip(volatility([0, 2, -1]).values(), expected))
    assert all(v == 0 for v in volatility([.4, .4, .4]).values())
    assert volatility([-1, 1]) == dict(zip(METRICS, (1, 2, 2, 2)))
    try:
        volatility([.4])
    except ValueError:
        pass
    else:
        raise AssertionError('Short-trajectory guard failed.')

    # Read scored turns and group by conversation
    rows = []
    with SOURCE.open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    groups = defaultdict(list)
    for row in rows:
        groups[row['conversation_id']].append(row)

    # Validate and compute
    output = []
    for cid, turns in groups.items():
        assert [int(r['turn_number']) for r in turns] == list(range(1, len(turns) + 1))
        assert len({r['label'] for r in turns}) == 1

        valid = [r for r in turns
                 if r['is_empty'] != 'True' and r['polarity'] != '']
        assert len(valid) >= 2, f'{cid}: fewer than 2 scored turns'

        result = dict(conversation_id=cid, label=turns[0]['label'],
                      total_turns=len(turns), scored_turns=len(valid),
                      empty_turns=len(turns) - len(valid),
                      truncated_turns=sum(r['truncated'] == 'True' for r in turns))
        for signal, column in SIGNALS.items():
            trajectory = [float(r[column]) for r in valid]
            result.update({f'{signal}_{k}': v
                           for k, v in volatility(trajectory).items()})
        output.append(result)

    # Write output
    with OUTPUT.open('x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)

    # Sanity check: independent NumPy verification on a sample
    saved = []
    with OUTPUT.open(encoding='utf-8', newline='') as f:
        saved = list(csv.DictReader(f))
    assert len(saved) == len(output)

    for row in saved:
        cid = row['conversation_id']
        valid = [r for r in groups[cid]
                 if r['is_empty'] != 'True' and r['polarity'] != '']
        assert int(row['scored_turns']) == len(valid)
        for signal, column in SIGNALS.items():
            x = np.array([float(r[column]) for r in valid], dtype=np.float64)
            delta = np.abs(np.diff(x))
            ref = (np.std(x, ddof=0), np.ptp(x), np.mean(delta), np.max(delta))
            for metric, ref_val in zip(METRICS, ref):
                actual = float(row[f'{signal}_{metric}'])
                assert math.isclose(actual, float(ref_val), rel_tol=1e-12, abs_tol=1e-12)

    scored = sum(len([r for r in t if r['is_empty'] != 'True'])
                 for t in groups.values())
    print(f'Step 7 complete: {len(output)} conversations, {scored} scored turns.')
    print(f'Output: {OUTPUT}')


if __name__ == '__main__':
    main()
