"""Step 13: Compute 7 variability metrics for all 9 emotion signals.

Reads cga_extended_scores.csv (sentiment, anger, toxicity, 7 Hartmann emotions)
and computes per-conversation metrics.

Metrics (Jahng et al. 2008, Kuppens et al. 2010):
  - population_sd, range: variability (order-independent)
  - mssd, mean_absolute_change, maximum_shift: instability (order-dependent)
  - ar1: emotional inertia (lag-1 autocorrelation)
  - slope: directional trend (OLS over turn index)
"""

import csv
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data' / 'processed' / 'cga_extended_scores.csv'
OUTPUT = ROOT / 'data' / 'processed' / 'cga_extended_volatility.csv'

SIGNALS = {
    'sentiment': 'polarity', 'anger': 'anger_score', 'toxicity': 'toxicity',
    'emo_anger': 'emo_anger', 'emo_disgust': 'emo_disgust',
    'emo_fear': 'emo_fear', 'emo_joy': 'emo_joy',
    'emo_sadness': 'emo_sadness', 'emo_surprise': 'emo_surprise',
}

METRICS = ('population_sd', 'range', 'mssd', 'mean_absolute_change',
           'maximum_shift', 'ar1', 'slope')


def compute_metrics(values):
    """Compute all 7 metrics for a trajectory of at least 2 values."""
    n = len(values)
    assert n >= 2
    x = np.array(values, dtype=np.float64)
    diffs = np.diff(x)
    abs_diffs = np.abs(diffs)
    pop_sd = float(np.std(x, ddof=0))

    # AR(1): undefined for constant trajectories or only 2 points
    if pop_sd == 0 or n == 2:
        ar1 = float('nan')
    else:
        ar1 = float(np.corrcoef(x[:-1], x[1:])[0, 1])

    # Slope: OLS of values over turn index
    if pop_sd == 0:
        slope = 0.0
    else:
        t = np.arange(n, dtype=np.float64)
        slope = float(np.cov(t, x, ddof=0)[0, 1] / np.var(t, ddof=0))

    return {
        'population_sd': pop_sd,
        'range': float(np.ptp(x)),
        'mssd': float(np.mean(diffs ** 2)),
        'mean_absolute_change': float(np.mean(abs_diffs)),
        'maximum_shift': float(np.max(abs_diffs)),
        'ar1': ar1,
        'slope': slope,
    }


def known_answer_checks():
    """Verify metrics against hand-calculated values."""
    r = compute_metrics([0, 2, -1])
    assert math.isclose(r['population_sd'], math.sqrt(14 / 9), abs_tol=1e-12)
    assert math.isclose(r['range'], 3, abs_tol=1e-12)
    assert math.isclose(r['mssd'], 6.5, abs_tol=1e-12)
    assert math.isclose(r['mean_absolute_change'], 2.5, abs_tol=1e-12)
    assert math.isclose(r['maximum_shift'], 3, abs_tol=1e-12)

    r = compute_metrics([4, 4, 4])
    assert r['population_sd'] == 0 and r['range'] == 0
    assert math.isnan(r['ar1']) and r['slope'] == 0

    r = compute_metrics([0, 1])
    assert math.isnan(r['ar1'])  # only 2 points

    r = compute_metrics([1, 2, 3, 4, 5])
    assert math.isclose(r['slope'], 1, abs_tol=1e-12)
    assert math.isclose(r['ar1'], 1, abs_tol=1e-6)


def main():
    if OUTPUT.exists():
        raise SystemExit(f'Output already exists: {OUTPUT}')

    csv.field_size_limit(10_000_000)
    known_answer_checks()

    # Read extended scores
    with SOURCE.open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))

    groups = defaultdict(list)
    for row in rows:
        groups[row['conversation_id']].append(row)
    print(f'{len(rows)} rows, {len(groups)} conversations')

    # Compute metrics per conversation
    output_rows = []
    for cid, turns in groups.items():
        turn_nums = [int(r['turn_number']) for r in turns]
        assert turn_nums == list(range(1, len(turns) + 1))

        valid = [r for r in turns if r['is_empty'] != 'True']
        assert len(valid) >= 2, f'{cid}: < 2 scored turns'

        result = {
            'conversation_id': cid,
            'label': turns[0]['label'],
            'total_turns': len(turns),
            'scored_turns': len(valid),
            'empty_turns': len(turns) - len(valid),
        }

        for signal_name, column in SIGNALS.items():
            trajectory = [float(r[column]) for r in valid]
            metrics = compute_metrics(trajectory)
            for metric_name, value in metrics.items():
                result[f'{signal_name}_{metric_name}'] = value

        output_rows.append(result)

    # Build fieldnames and write
    meta_fields = ['conversation_id', 'label', 'total_turns', 'scored_turns', 'empty_turns']
    metric_fields = [f'{s}_{m}' for s in SIGNALS for m in METRICS]
    all_fields = meta_fields + metric_fields

    with OUTPUT.open('x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=all_fields)
        writer.writeheader()
        writer.writerows(output_rows)

    # Verify output
    with OUTPUT.open(encoding='utf-8', newline='') as f:
        saved = list(csv.DictReader(f))
    assert len(saved) == len(output_rows)

    nan_ar1 = sum(1 for r in saved for s in SIGNALS if r[f'{s}_ar1'] == 'nan')

    print(f'Step 13 complete: {len(output_rows)} conversations, '
          f'{len(SIGNALS)} signals, {len(METRICS)} metrics.')
    print(f'  {len(metric_fields)} metric columns, {nan_ar1} NaN AR(1) values.')
    print(f'  Output: {OUTPUT}')


if __name__ == '__main__':
    main()
