"""Step 8A: approved descriptive summaries and ECDFs only."""
import csv
import hashlib
import json
import math
import os
import platform
import statistics as stats
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.cache/preliminary_plot_dependencies'))
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / '.cache/step_8a_matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

SOURCE = ROOT / 'data/processed/cga_volatility.csv'
OUT = ROOT / 'reports/step_8a'
LABELS = ('stable', 'derailed')
METRICS = {'population_sd': 'Population SD', 'range': 'Range',
           'mean_absolute_change': 'Mean absolute consecutive change',
           'maximum_shift': 'Maximum absolute consecutive change'}


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def data_hashes():
    return {p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT / 'data').rglob('*') if p.is_file()}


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
        raise SystemExit('Step 8A output folder already exists; refusing to overwrite outputs.')
    before = data_hashes()
    step7 = json.loads((ROOT / '.docs/step_7_run.json').read_text(encoding='utf-8'))
    assert sha(SOURCE) == step7['output_sha256'], 'Input differs from verified Step 7 output.'
    rows = read_csv(SOURCE)
    counts = Counter(r['label'] for r in rows)
    assert counts == {'stable': 1665, 'derailed': 1677}
    assert len(rows) == len({r['conversation_id'] for r in rows}) == 3342
    values = {}
    summary, differences = [], []
    for signal in ('sentiment', 'anger'):
        for metric in METRICS:
            pair = {}
            for label in LABELS:
                x = [float(r[f'{signal}_{metric}']) for r in rows if r['label'] == label]
                assert all(math.isfinite(v) and v >= 0 for v in x)
                values[signal, metric, label] = x
                q1, q2, q3 = stats.quantiles(x, n=4, method='inclusive')
                result = dict(signal=signal, measure=metric, label=label, conversations=len(x),
                              mean=stats.mean(x), median=stats.median(x), population_sd=stats.pstdev(x),
                              q1=q1, q2=q2, q3=q3)
                summary.append(result)
                pair[label] = result
            differences.append(dict(signal=signal, measure=metric,
                                    mean_difference=pair['derailed']['mean']-pair['stable']['mean'],
                                    median_difference=pair['derailed']['median']-pair['stable']['median']))
    OUT.mkdir(parents=True)
    write_csv('group_summaries.csv', summary)
    write_csv('descriptive_differences.csv', differences)

    verified_stats = 0
    for row in read_csv(OUT / 'group_summaries.csv'):
        x = np.array(values[row['signal'], row['measure'], row['label']])
        q = np.quantile(x, [.25, .5, .75], method='linear')
        reference = dict(mean=np.mean(x), median=np.median(x), population_sd=np.std(x, ddof=0),
                         q1=q[0], q2=q[1], q3=q[2])
        assert int(row['conversations']) == len(x)
        for k, v in reference.items():
            assert math.isclose(float(row[k]), float(v), rel_tol=1e-12, abs_tol=1e-12)
            verified_stats += 1
    for row in read_csv(OUT / 'descriptive_differences.csv'):
        stable = np.array(values[row['signal'], row['measure'], 'stable'])
        derailed = np.array(values[row['signal'], row['measure'], 'derailed'])
        assert math.isclose(float(row['mean_difference']), float(np.mean(derailed)-np.mean(stable)), abs_tol=1e-12)
        assert math.isclose(float(row['median_difference']), float(np.median(derailed)-np.median(stable)), abs_tol=1e-12)

    ecdf_curves = 0
    for signal in ('sentiment', 'anger'):
        fig, axes = plt.subplots(2, 2, figsize=(12, 9))
        fig.subplots_adjust(left=.08, right=.97, bottom=.09, top=.84, wspace=.32, hspace=.42)
        for ax, (metric, title) in zip(axes.flat, METRICS.items()):
            xmax = max(max(values[signal, metric, label]) for label in LABELS)
            xmax = xmax * 1.03 if xmax else 1
            for label, color in (('stable', '#2673a6'), ('derailed', '#cc653d')):
                raw = np.array(values[signal, metric, label])
                x, frequencies = np.unique(raw, return_counts=True)
                y = np.cumsum(frequencies) / len(raw)
                assert frequencies.sum() == counts[label]
                assert np.all(np.diff(x) > 0) and np.all(np.diff(y) > 0) and y[-1] == 1
                # Check the ECDF definition at every jump, including ties.
                assert np.allclose(y, [np.count_nonzero(raw <= v)/len(raw) for v in x], rtol=0, atol=1e-15)
                ax.step(np.r_[0, x, xmax], np.r_[0, y, 1], where='post', color=color,
                        linewidth=1.7, label=f'{label.capitalize()} (N={len(raw):,})')
                ecdf_curves += 1
            ax.set_title(title, fontsize=11)
            ax.set_xlabel(f'{signal.capitalize()} volatility (original score units)')
            ax.set_ylabel('Fraction of conversations at or below x')
            ax.set_xlim(0, xmax)
            ax.set_ylim(0, 1.02)
            ax.grid(alpha=.2)
            ax.legend(loc='lower right', fontsize=8)
        fig.suptitle(f'Step 8A: {signal.capitalize()} volatility distributions\n'
                     'Descriptive ECDFs | All turns, including attacks', fontsize=14)
        fig.savefig(OUT / f'{signal}_ecdf.png', dpi=160)
        plt.close(fig)

    after = data_hashes()
    assert before == after, 'An existing data file changed.'
    meta = dict(step='8A', completed_utc=datetime.now(timezone.utc).isoformat(),
                input=SOURCE.relative_to(ROOT).as_posix(), input_sha256=sha(SOURCE),
                conversations=len(rows), counts=dict(counts), excluded_conversations=0,
                group_sd='population SD, sqrt(sum((x-mean(x))^2)/N), ddof=0',
                quartiles="statistics.quantiles(n=4, method='inclusive'); equivalent to NumPy linear quantiles",
                differences='derailed minus stable; unstandardized mean and median differences in original units',
                ecdf='F(x)=number of observations <= x divided by N; right-continuous steps; ties combined; no smoothing or bins',
                weighting='one value per conversation per measure; equal weight within group',
                python=platform.python_version(), numpy=np.__version__, matplotlib=matplotlib.__version__,
                random_seed='not applicable; deterministic full-dataset summaries',
                data_sha256_before=before, data_sha256_after=after, script_sha256=sha(Path(__file__)),
                output_sha256={p.name: sha(p) for p in OUT.iterdir() if p.is_file()},
                verification=dict(status='PASS', summary_values=verified_stats, raw_differences=16,
                                  ecdf_curves=ecdf_curves, numerical_tolerance=1e-12,
                                  method='NumPy checks against CSV read-back; ECDF counts checked at every jump',
                                  input_hash_matches_step7=True, all_existing_data_unchanged=True))
    (OUT / 'run.json').write_text(json.dumps(meta, indent=2)+'\n', encoding='utf-8')

    lines = ['# Step 8A: Descriptive comparison of CGA emotional volatility', '',
             '## Scope and approved conventions', '',
             'Compared all 3,342 conversations: 1,665 stable and 1,677 derailed. No conversations were excluded. '
             'Each conversation has equal weight within its group. Existing turn scores and volatility values were not changed.', '',
             'The user approved population SD (divide by N) for the group summaries, inclusive quartiles, and ECDF plots. '
             'Group SD describes the spread across conversations. It is separate from the within-conversation SD used as one volatility measure.', '',
             'Quartiles use `statistics.quantiles(n=4, method="inclusive")`: linear interpolation at index (N - 1) * p '
             'in the sorted values, with p = 0.25, 0.50, 0.75. Q2 equals the median. '
             'Raw differences are derailed minus stable, in original score units. They are not standardized effect sizes.', '',
             'All attack turns, missing-score handling, and Step 7 formulas remain as approved. '
             'No statistical tests were performed or selected; no effect sizes were calculated and no measures were ranked.', '',
             '## Group summaries', '', 'Numbers below are rounded to four decimals. CSV outputs retain full precision.']
    for signal in ('sentiment', 'anger'):
        lines += ['', f'### {signal.capitalize()}', '',
                  '| Measure | Group | Mean | Median / Q2 | Group population SD | Q1 | Q3 |',
                  '| --- | --- | ---: | ---: | ---: | ---: | ---: |']
        for r in summary:
            if r['signal'] == signal:
                lines.append(f"| {METRICS[r['measure']]} | {r['label']} | " +
                             ' | '.join(f'{r[k]:.4f}' for k in ('mean','median','population_sd','q1','q3'))+' |')
    lines += ['', '## Direction and size of descriptive differences', '',
              'Positive differences mean a higher group mean or median in derailed conversations; negative differences mean a lower value.', '',
              '| Signal | Measure | Mean difference | Median difference |', '| --- | --- | ---: | ---: |']
    for r in differences:
        lines.append(f"| {r['signal']} | {METRICS[r['measure']]} | {r['mean_difference']:+.4f} | {r['median_difference']:+.4f} |")
    higher_means = sum(r['mean_difference'] > 0 for r in differences)
    higher_medians = sum(r['median_difference'] > 0 for r in differences)
    lines += ['', f'Derailed conversations have higher means in {higher_means} of 8 measurements and higher medians in '
              f'{higher_medians} of 8. These are observed differences in this dataset, not significance or predictive-performance claims.', '',
              '## Distribution plots', '',
              'An ECDF gives the fraction of conversations whose value is at or below the horizontal-axis value. '
              'For example, y = 0.75 means 75% of that group is at or below x. '
              'A curve farther right at a given fraction indicates higher values at that fraction. '
              'These step plots retain every observation, including extreme values; there is no binning or smoothing. '
              'Axes are shared between groups within each panel, but differ across measures and signals.', '',
              '![Sentiment ECDFs](../reports/step_8a/sentiment_ecdf.png)', '',
              '![Anger ECDFs](../reports/step_8a/anger_ecdf.png)', '',
              '## Verification and execution', '',
              f'Python {meta["python"]}, NumPy {meta["numpy"]}, Matplotlib {meta["matplotlib"]}. '
              'Reused the locally installed plotting dependencies from the prototype. No new dependencies or models were added. '
              'No random sampling or random seed is involved.', '',
              'Verified group membership and unique conversation IDs, the input checksum against Step 7, '
              'all 96 saved summary entries (including Q2), all 16 raw differences, and all 16 ECDF curves. '
              'Summary checks used independent NumPy calculations with 1e-12 tolerance. '
              'ECDF counts were checked at every unique observed value. All existing files under `data/` have unchanged hashes.', '',
              '## Limitations', '',
              'Attack turns are included, so this does not establish advance prediction of attacks. '
              'Model errors, sarcasm, anger calibration, 332 truncated inputs, and 134 gaps bridged over empty turns carry over from earlier steps. '
              'Conversation length can affect volatility; no length adjustment was applied. '
              'Absolute changes measure size, not direction. Sentiment and anger use different scales, '
              'so raw differences should not be used to rank measures across scales. '
              'These summaries do not establish statistical significance, causation, or a best measure.', '',
              '## Files and reproduction', '',
              '- `scripts/describe_cga_volatility.py`: reproducible summaries, plots, verification and report.',
              '- `reports/step_8a/group_summaries.csv`: 16 group/measure rows, including N, mean, median, population SD, Q1, Q2 and Q3.',
              '- `reports/step_8a/descriptive_differences.csv`: eight mean and median comparisons.',
              '- `reports/step_8a/sentiment_ecdf.png` and `anger_ecdf.png`: four panels each.',
              '- `reports/step_8a/run.json`: conventions, versions, counts, file hashes and verification.',
              '- `.docs/step_8a_descriptive_comparison.md`: this report.', '',
              'Run `.\\.venv\\Scripts\\python.exe scripts/describe_cga_volatility.py` from the project root. '
              'The script refuses to overwrite an existing Step 8A output folder. '
              'Plotting uses `.cache/preliminary_plot_dependencies`; its version pins are recorded in '
              '`reports/preliminary_prototype/requirements-plotting.txt`.', '',
              '## Short plain-language summary', '',
              f'All 3,342 conversations were compared using the eight existing measurements. Derailed conversations had higher '
              f'averages in {higher_means} of eight measurements and higher middle values in {higher_medians} of eight. '
              'The tables show the sizes of these differences, and the plots show the full distributions. '
              'The original data are unchanged. Statistical testing and choosing a best measure remain outside this step.', '']
    (ROOT / '.docs/step_8a_descriptive_comparison.md').write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps(differences, indent=2))
    print('Step 8A complete; all checks passed.')


if __name__ == '__main__':
    main()
