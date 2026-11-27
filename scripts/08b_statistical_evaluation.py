"""Step 8B: Page-clustered OLS tests (RQ2) and ROC AUC discrimination (RQ3).

Model: volatility = intercept + beta * derailed + residual
  - CRV1 sandwich SEs clustered by Wikipedia page (1,701 clusters)
  - Holm correction across 8 tests at alpha = 0.05
  - AUC: higher volatility -> derailed, half credit for ties
"""

import csv
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import rankdata
from statsmodels.regression.linear_model import OLS
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/processed/cga_volatility.csv'
RAW = ROOT / 'data/raw/conversations-gone-awry-corpus/conversations.json'
OUT = ROOT / 'reports/step_8b'
METRICS = {'population_sd': 'Population SD', 'range': 'Range',
           'mean_absolute_change': 'Mean absolute change',
           'maximum_shift': 'Maximum shift'}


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
        raise SystemExit('Step 8B outputs already exist; refusing to overwrite.')

    rows = read_csv(SOURCE)
    raw = json.loads(RAW.read_text(encoding='utf-8'))
    assert len(rows) == 3342
    assert Counter(r['label'] for r in rows) == {'stable': 1665, 'derailed': 1677}

    # Page clustering
    page_ids = []
    for r in rows:
        metadata = raw[r['conversation_id']]
        assert r['label'] == ('derailed' if metadata['conversation_has_personal_attack'] else 'stable')
        page_ids.append(str(metadata['page_id']))
    _, groups = np.unique(page_ids, return_inverse=True)
    G = len(set(page_ids))
    N = len(rows)
    assert G == 1701

    d = np.array([int(r['label'] == 'derailed') for r in rows])
    X = np.column_stack((np.ones(N), d))
    n_d, n_s = int(d.sum()), int((1 - d).sum())

    # RQ2: page-clustered OLS + RQ3: AUC
    rq2, rq3 = [], []
    for signal in ('sentiment', 'anger'):
        for metric in METRICS:
            y = np.array([float(r[f'{signal}_{metric}']) for r in rows])

            # OLS with clustered SEs
            fit = OLS(y, X, missing='raise').fit(
                cov_type='cluster', use_t=True,
                cov_kwds={'groups': groups, 'use_correction': True,
                          'df_correction': True})
            delta = float(fit.params[1])
            se = float(fit.bse[1])
            t_stat = float(fit.tvalues[1])
            p_raw = float(fit.pvalues[1])

            # Sanity: beta should equal the raw mean difference
            stable_vals, derailed_vals = y[d == 0], y[d == 1]
            assert math.isclose(delta,
                                float(np.mean(derailed_vals) - np.mean(stable_vals)),
                                rel_tol=1e-10)

            rq2.append(dict(signal=signal, measure=metric,
                            n_stable=n_s, n_derailed=n_d, page_clusters=G,
                            mean_difference=delta, clustered_standard_error=se,
                            t_statistic=t_stat, degrees_of_freedom=G - 1, p_raw=p_raw))

            # AUC via average ranks (higher = derailed)
            ranks = rankdata(y, method='average')
            u_d = float(ranks[d == 1].sum() - n_d * (n_d + 1) / 2)
            auc = u_d / (n_d * n_s)
            rb = 2 * auc - 1

            # Sanity: AUC matches direct pair counting
            wins = sum(int(np.count_nonzero(v > stable_vals)) for v in derailed_vals)
            ties = sum(int(np.count_nonzero(v == stable_vals)) for v in derailed_vals)
            assert math.isclose(auc, (wins + 0.5 * ties) / (n_d * n_s), abs_tol=1e-15)

            rq3.append(dict(signal=signal, measure=metric,
                            n_stable=n_s, n_derailed=n_d,
                            roc_auc=auc, rank_biserial=rb))

    # Holm correction
    raw_p = np.array([r['p_raw'] for r in rq2])
    reject, adjusted, _, _ = multipletests(raw_p, alpha=0.05, method='holm')
    for i, r in enumerate(rq2):
        r['p_holm'] = float(adjusted[i])
        r['reject_holm_0_05'] = bool(reject[i])

    # Write results
    OUT.mkdir(parents=True)
    write_csv('rq2_clustered_mean_comparisons.csv', rq2)
    write_csv('rq3_descriptive_discrimination.csv', rq3)

    # Summary
    significant = sum(reject)
    best = max(rq3, key=lambda r: r['roc_auc'])
    print(f'Step 8B complete: {significant}/8 significant after Holm.')
    print(f'Best AUC: {best["signal"]} {METRICS[best["measure"]]} = {best["roc_auc"]:.4f}')
    print(f'Output: {OUT}')


if __name__ == '__main__':
    main()
