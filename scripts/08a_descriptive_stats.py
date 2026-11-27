"""Step 8A: Descriptive summaries and ECDF plots for volatility by group.

Computes group means, medians, quartiles, and differences for all 8
volatility measures. Generates ECDF plots comparing stable vs derailed.
"""

import csv
import math
import statistics as stats
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/processed/cga_volatility.csv'
OUT = ROOT / 'reports/step_8a'
LABELS = ('stable', 'derailed')
METRICS = {'population_sd': 'Population SD', 'range': 'Range',
           'mean_absolute_change': 'Mean absolute consecutive change',
           'maximum_shift': 'Maximum absolute consecutive change'}


def read_csv(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def write_csv(name, rows):
    with (OUT / name).open('x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    if OUT.exists():
        raise SystemExit('Step 8A outputs already exist.')

    rows = read_csv(SOURCE)
    counts = Counter(r['label'] for r in rows)
    assert counts == {'stable': 1665, 'derailed': 1677}
    assert len(rows) == 3342

    # Compute group summaries and differences
    values = {}
    summary, differences = [], []
    for signal in ('sentiment', 'anger'):
        for metric in METRICS:
            pair = {}
            for label in LABELS:
                x = [float(r[f'{signal}_{metric}']) for r in rows if r['label'] == label]
                values[signal, metric, label] = x
                q1, q2, q3 = stats.quantiles(x, n=4, method='inclusive')
                result = dict(signal=signal, measure=metric, label=label,
                              conversations=len(x), mean=stats.mean(x),
                              median=stats.median(x), population_sd=stats.pstdev(x),
                              q1=q1, q2=q2, q3=q3)
                summary.append(result)
                pair[label] = result
            differences.append(dict(
                signal=signal, measure=metric,
                mean_difference=pair['derailed']['mean'] - pair['stable']['mean'],
                median_difference=pair['derailed']['median'] - pair['stable']['median']))

    OUT.mkdir(parents=True)
    write_csv('group_summaries.csv', summary)
    write_csv('descriptive_differences.csv', differences)

    # ECDF plots
    for signal in ('sentiment', 'anger'):
        fig, axes = plt.subplots(2, 2, figsize=(12, 9))
        fig.subplots_adjust(left=.08, right=.97, bottom=.09, top=.84, wspace=.32, hspace=.42)
        for ax, (metric, title) in zip(axes.flat, METRICS.items()):
            xmax = max(max(values[signal, metric, label]) for label in LABELS) * 1.03
            for label, color in (('stable', '#2673a6'), ('derailed', '#cc653d')):
                raw = np.array(values[signal, metric, label])
                x, freq = np.unique(raw, return_counts=True)
                y = np.cumsum(freq) / len(raw)
                ax.step(np.r_[0, x, xmax], np.r_[0, y, 1], where='post',
                        color=color, linewidth=1.7,
                        label=f'{label.capitalize()} (N={len(raw):,})')
            ax.set_title(title, fontsize=11)
            ax.set_xlabel(f'{signal.capitalize()} volatility')
            ax.set_ylabel('Fraction at or below x')
            ax.set_xlim(0, xmax)
            ax.set_ylim(0, 1.02)
            ax.grid(alpha=.2)
            ax.legend(loc='lower right', fontsize=8)
        fig.suptitle(f'{signal.capitalize()} volatility distributions (ECDF)', fontsize=14)
        fig.savefig(OUT / f'{signal}_ecdf.png', dpi=160)
        plt.close(fig)

    higher = sum(r['mean_difference'] > 0 for r in differences)
    print(f'Step 8A complete: {higher}/8 measures higher in derailed.')
    print(f'Output: {OUT}')


if __name__ == '__main__':
    main()
