"""Step 10: Conversation-length analysis and length-adjusted volatility.

Tests whether derailed conversations are significantly longer, then reruns
all 8 volatility comparisons with n_scored_turns as a covariate:
  volatility = intercept + beta1 * derailed + beta2 * n_scored_turns + residual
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
STEP8B_RQ2 = ROOT / 'reports/step_8b/rq2_clustered_mean_comparisons.csv'
STEP8B_RQ3 = ROOT / 'reports/step_8b/rq3_descriptive_discrimination.csv'
OUT = ROOT / 'reports/step_10'
METRICS = ('population_sd', 'range', 'mean_absolute_change', 'maximum_shift')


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
        raise SystemExit(f'Step 10 outputs already exist: {OUT}')

    rows = read_csv(SOURCE)
    raw = json.loads(RAW.read_text(encoding='utf-8'))
    assert len(rows) == 3342
    assert Counter(r['label'] for r in rows) == {'stable': 1665, 'derailed': 1677}

    # Page clustering (same as Step 8B)
    page_ids = [str(raw[r['conversation_id']]['page_id']) for r in rows]
    _, groups = np.unique(page_ids, return_inverse=True)
    G = len(set(page_ids))
    N = len(rows)
    assert G == 1701

    d = np.array([int(r['label'] == 'derailed') for r in rows])
    n_d, n_s = int(d.sum()), int((1 - d).sum())
    length = np.array([int(r['scored_turns']) for r in rows], dtype=float)

    step8b_rq2 = {(r['signal'], r['measure']): r for r in read_csv(STEP8B_RQ2)}
    step8b_rq3 = {(r['signal'], r['measure']): r for r in read_csv(STEP8B_RQ3)}

    # Part 1: Length descriptives
    length_desc = []
    for name, vals in [('stable', length[d == 0].tolist()),
                       ('derailed', length[d == 1].tolist())]:
        q1, q2, q3 = statistics.quantiles(vals, n=4, method='inclusive')
        length_desc.append(dict(group=name, n=len(vals),
                                mean=statistics.mean(vals), median=q2,
                                population_sd=statistics.pstdev(vals),
                                q1=q1, q3=q3, minimum=min(vals), maximum=max(vals)))

    # Part 2: Test length difference (page-clustered OLS)
    X_len = np.column_stack((np.ones(N), d))
    fit_len = OLS(length, X_len, missing='raise').fit(
        cov_type='cluster', use_t=True,
        cov_kwds={'groups': groups, 'use_correction': True, 'df_correction': True})
    length_test = dict(variable='scored_turns',
                       mean_stable=float(np.mean(length[d == 0])),
                       mean_derailed=float(np.mean(length[d == 1])),
                       mean_difference=float(fit_len.params[1]),
                       clustered_se=float(fit_len.bse[1]),
                       t_statistic=float(fit_len.tvalues[1]),
                       degrees_of_freedom=G - 1,
                       p_value=float(fit_len.pvalues[1]),
                       significant_at_0_05=float(fit_len.pvalues[1]) < 0.05)

    # Sanity: beta = raw mean difference
    assert math.isclose(float(fit_len.params[1]),
                        float(np.mean(length[d == 1]) - np.mean(length[d == 0])),
                        rel_tol=1e-10)

    # Part 3: Length-adjusted volatility (OLS with length covariate)
    X_adj = np.column_stack((np.ones(N), d, length))
    adjusted_rq2 = []
    residual_rq3 = []

    for signal in ('sentiment', 'anger'):
        for metric in METRICS:
            y = np.array([float(r[f'{signal}_{metric}']) for r in rows])

            fit = OLS(y, X_adj, missing='raise').fit(
                cov_type='cluster', use_t=True,
                cov_kwds={'groups': groups, 'use_correction': True,
                          'df_correction': True})

            orig = step8b_rq2[(signal, metric)]
            orig_auc = float(step8b_rq3[(signal, metric)]['roc_auc'])

            adjusted_rq2.append(dict(
                signal=signal, measure=metric,
                original_beta=float(orig['mean_difference']),
                original_holm_p=float(orig['p_holm']),
                original_auc=orig_auc,
                adjusted_beta1=float(fit.params[1]),
                adjusted_se1=float(fit.bse[1]),
                adjusted_t1=float(fit.tvalues[1]),
                adjusted_p_raw=float(fit.pvalues[1]),
                length_beta2=float(fit.params[2]),
                length_se2=float(fit.bse[2]),
                length_t2=float(fit.tvalues[2]),
                length_p2=float(fit.pvalues[2]),
            ))

            # Residual AUC: rank separation after removing length effect
            fit_y_on_l = OLS(y, np.column_stack((np.ones(N), length))).fit()
            y_residual = y - fit_y_on_l.fittedvalues
            ranks_r = rankdata(y_residual, method='average')
            u_d_r = float(ranks_r[d == 1].sum() - n_d * (n_d + 1) / 2)
            auc_r = u_d_r / (n_d * n_s)

            residual_rq3.append(dict(
                signal=signal, measure=metric,
                original_auc=orig_auc,
                residual_auc=auc_r,
                residual_rank_biserial=2 * auc_r - 1,
                auc_change=auc_r - orig_auc,
            ))

    # Holm correction on adjusted p-values
    raw_p = np.array([r['adjusted_p_raw'] for r in adjusted_rq2])
    reject, adjusted_p, _, _ = multipletests(raw_p, alpha=0.05, method='holm')
    for i, r in enumerate(adjusted_rq2):
        r['adjusted_p_holm'] = float(adjusted_p[i])
        r['reject_holm_0_05'] = bool(reject[i])

    # Write outputs
    OUT.mkdir(parents=True)
    write_csv('length_descriptives.csv', length_desc)
    write_csv('length_test.csv', [length_test])
    write_csv('adjusted_rq2_with_length.csv', adjusted_rq2)
    write_csv('residual_rq3_auc.csv', residual_rq3)

    # Summary
    significant = sum(reject)
    best_res = max(residual_rq3, key=lambda r: r['residual_auc'])
    print(f'Step 10 complete.')
    print(f'  Length diff: {length_test["mean_difference"]:.3f} turns (p={length_test["p_value"]:.4e})')
    print(f'  Adjusted: {significant}/8 significant after Holm')
    print(f'  Best residual AUC: {best_res["signal"]} {best_res["measure"]} = {best_res["residual_auc"]:.4f}')
    print(f'  Output: {OUT}')


if __name__ == '__main__':
    main()
