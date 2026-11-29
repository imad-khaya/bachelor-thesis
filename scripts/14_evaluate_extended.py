"""Step 14: Statistical evaluation of all 9 signals x 7 metrics.

Runs four analysis conditions:
  1. Full-conversation comparison (page-clustered OLS + AUC)
  2. Length-adjusted comparison (OLS with n_scored_turns covariate)
  3. Attack-turn dominance (% where attack turn has highest score)
  4. Pre-attack comparison (remove attack turn, recompute volatility)

Also validates anger models (Baber vs Hartmann correlation).
"""

import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import rankdata
from statsmodels.regression.linear_model import OLS
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]

METRIC_CATEGORY = {
    'population_sd': 'variability', 'range': 'variability',
    'mssd': 'instability', 'mean_absolute_change': 'instability',
    'maximum_shift': 'instability', 'ar1': 'inertia', 'slope': 'direction',
}

EXTENDED_VOL = ROOT / 'data' / 'processed' / 'cga_extended_volatility.csv'
EXTENDED_SCORES = ROOT / 'data' / 'processed' / 'cga_extended_scores.csv'
RAW = ROOT / 'data' / 'raw' / 'conversations-gone-awry-corpus' / 'conversations.json'
OUT = ROOT / 'reports' / 'step_14'

SIGNALS = {
    'sentiment': 'polarity', 'anger': 'anger_score', 'toxicity': 'toxicity',
    'emo_anger': 'emo_anger', 'emo_disgust': 'emo_disgust',
    'emo_fear': 'emo_fear', 'emo_joy': 'emo_joy',
    'emo_sadness': 'emo_sadness', 'emo_surprise': 'emo_surprise',
}
METRICS = ('population_sd', 'range', 'mssd', 'mean_absolute_change',
           'maximum_shift', 'ar1', 'slope')


def read_csv(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def write_csv(name, rows):
    if not rows:
        return
    with (OUT / name).open('x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def cohens_d(group0, group1):
    """Pooled Cohen's d (derailed minus stable)."""
    n0, n1 = len(group0), len(group1)
    var0, var1 = np.var(group0, ddof=1), np.var(group1, ddof=1)
    pooled_sd = math.sqrt(((n0 - 1) * var0 + (n1 - 1) * var1) / (n0 + n1 - 2))
    if pooled_sd == 0:
        return 0.0
    return float((np.mean(group1) - np.mean(group0)) / pooled_sd)


def run_comparison(y, d, groups, G, N):
    """Page-clustered OLS + AUC for one measure. Returns (rq2, rq3) or (None, None) if NaN."""
    if np.any(np.isnan(y)):
        return None, None

    n_d, n_s = int(d.sum()), N - int(d.sum())
    X = np.column_stack((np.ones(N), d))

    fit = OLS(y, X, missing='raise').fit(
        cov_type='cluster', use_t=True,
        cov_kwds={'groups': groups, 'use_correction': True, 'df_correction': True})

    # Sanity: beta = mean difference
    stable_vals, derailed_vals = y[d == 0], y[d == 1]
    assert math.isclose(float(fit.params[1]),
                        float(np.mean(derailed_vals) - np.mean(stable_vals)),
                        rel_tol=1e-10)

    rq2 = dict(
        mean_stable=float(np.mean(stable_vals)),
        mean_derailed=float(np.mean(derailed_vals)),
        mean_difference=float(fit.params[1]),
        clustered_se=float(fit.bse[1]),
        t_statistic=float(fit.tvalues[1]),
        degrees_of_freedom=G - 1,
        p_raw=float(fit.pvalues[1]),
        cohens_d=cohens_d(stable_vals, derailed_vals),
    )

    # AUC
    ranks = rankdata(y, method='average')
    u_d = float(ranks[d == 1].sum() - n_d * (n_d + 1) / 2)
    auc = u_d / (n_d * n_s)
    rq3 = dict(roc_auc=auc, rank_biserial=2 * auc - 1)
    return rq2, rq3


def run_length_adjusted(y, d, lengths, groups, G, N):
    """OLS with length covariate. Returns dict or None if NaN."""
    if np.any(np.isnan(y)):
        return None
    X = np.column_stack((np.ones(N), d, lengths))
    fit = OLS(y, X, missing='raise').fit(
        cov_type='cluster', use_t=True,
        cov_kwds={'groups': groups, 'use_correction': True, 'df_correction': True})
    return dict(
        beta_derailed=float(fit.params[1]), se_derailed=float(fit.bse[1]),
        t_derailed=float(fit.tvalues[1]), p_derailed=float(fit.pvalues[1]),
        beta_length=float(fit.params[2]), se_length=float(fit.bse[2]),
        t_length=float(fit.tvalues[2]), p_length=float(fit.pvalues[2]),
    )


def compute_volatility(values):
    """Compute all 7 metrics for one trajectory. Mirrors Step 13."""
    n = len(values)
    assert n >= 2
    x = np.array(values, dtype=np.float64)
    diffs = np.diff(x)
    pop_sd = float(np.std(x, ddof=0))
    return {
        'population_sd': pop_sd,
        'range': float(np.ptp(x)),
        'mssd': float(np.mean(diffs ** 2)),
        'mean_absolute_change': float(np.mean(np.abs(diffs))),
        'maximum_shift': float(np.max(np.abs(diffs))),
        'ar1': float('nan') if (pop_sd == 0 or n == 2) else float(np.corrcoef(x[:-1], x[1:])[0, 1]),
        'slope': 0.0 if pop_sd == 0 else float(np.cov(np.arange(n, dtype=np.float64), x, ddof=0)[0, 1] / np.var(np.arange(n, dtype=np.float64), ddof=0)),
    }


def apply_holm(results, p_key, out_key_p, out_key_reject):
    """Apply Holm correction to testable results (those with the p_key)."""
    testable = [r for r in results if p_key in r]
    if not testable:
        return
    raw_p = np.array([r[p_key] for r in testable])
    reject, adjusted, _, _ = multipletests(raw_p, alpha=0.05, method='holm')
    for i, r in enumerate(testable):
        r[out_key_p] = float(adjusted[i])
        r[out_key_reject] = bool(reject[i])


def main():
    if OUT.exists():
        raise SystemExit(f'Output directory already exists: {OUT}')

    csv.field_size_limit(10_000_000)

    # Load data
    vol_rows = read_csv(EXTENDED_VOL)
    raw = json.loads(RAW.read_text(encoding='utf-8'))
    scores_rows = read_csv(EXTENDED_SCORES)

    assert len(vol_rows) == 3342
    row_order = [r['conversation_id'] for r in vol_rows]
    labels = {r['conversation_id']: r['label'] for r in vol_rows}
    assert Counter(labels.values()) == {'stable': 1665, 'derailed': 1677}

    # Page clustering
    page_ids = [str(raw[cid]['page_id']) for cid in row_order]
    _, cluster_groups = np.unique(page_ids, return_inverse=True)
    G = len(set(page_ids))
    N = len(row_order)
    assert G == 1701

    d = np.array([int(labels[cid] == 'derailed') for cid in row_order])
    n_d, n_s = int(d.sum()), int((1 - d).sum())
    lengths = np.array([int(r['scored_turns']) for r in vol_rows], dtype=np.float64)

    convos = defaultdict(list)
    for r in scores_rows:
        convos[r['conversation_id']].append(r)

    OUT.mkdir(parents=True)

    # ── Part 1: Full-conversation comparison ──
    print('Part 1: Full-conversation comparison...')
    full_results, full_auc, skipped = [], [], []
    for signal in SIGNALS:
        for metric in METRICS:
            col = f'{signal}_{metric}'
            values = [float(r[col]) if r[col] not in ('nan', '') else float('nan')
                      for r in vol_rows]
            y = np.array(values)
            rq2, rq3 = run_comparison(y, d, cluster_groups, G, N)
            meta = dict(signal=signal, metric=metric,
                        category=METRIC_CATEGORY[metric])
            if rq2 is None:
                skipped.append(dict(**meta, skipped='NaN values',
                                    nan_count=int(np.sum(np.isnan(y)))))
                continue
            full_results.append(dict(**meta, **rq2))
            full_auc.append(dict(**meta, **rq3))

    apply_holm(full_results, 'p_raw', 'p_holm', 'reject_holm')
    write_csv('full_comparison.csv', full_results)
    write_csv('full_skipped.csv', skipped)
    write_csv('full_auc.csv', full_auc)
    n_sig = sum(1 for r in full_results if r.get('reject_holm'))
    print(f'  {len(full_results)} testable, {n_sig} significant, {len(skipped)} skipped')

    # ── Part 2: Length-adjusted ──
    print('Part 2: Length-adjusted comparison...')
    len_results = []
    for signal in SIGNALS:
        for metric in METRICS:
            col = f'{signal}_{metric}'
            values = [float(r[col]) if r[col] not in ('nan', '') else float('nan')
                      for r in vol_rows]
            y = np.array(values)
            result = run_length_adjusted(y, d, lengths, cluster_groups, G, N)
            meta = dict(signal=signal, metric=metric,
                        category=METRIC_CATEGORY[metric])
            if result is None:
                len_results.append(dict(**meta, skipped='NaN values'))
                continue
            len_results.append(dict(**meta, **result))

    testable_len = [r for r in len_results if 'p_derailed' in r]
    apply_holm(testable_len, 'p_derailed', 'p_holm_derailed', 'reject_holm_derailed')
    write_csv('length_adjusted.csv', testable_len)
    n_sig_len = sum(1 for r in testable_len if r.get('reject_holm_derailed'))
    print(f'  {len(testable_len)} testable, {n_sig_len} significant')

    # ── Part 3: Attack-turn dominance ──
    print('Part 3: Attack-turn dominance...')
    dominance_rows = []
    for signal, col in SIGNALS.items():
        max_on_attack = total = 0
        for cid in row_order:
            if labels[cid] != 'derailed':
                continue
            total += 1
            turns = convos[cid]
            scored = [(i, float(t[col])) for i, t in enumerate(turns)
                      if t.get(col, '') != '' and t['is_empty'] != 'True']
            if scored and max(scored, key=lambda x: x[1])[0] == len(turns) - 1:
                max_on_attack += 1
        dominance_rows.append(dict(signal=signal, total_derailed=total,
                                   max_on_attack=max_on_attack,
                                   pct=max_on_attack / total * 100))
    write_csv('attack_dominance.csv', dominance_rows)

    # ── Part 4: Pre-attack analysis ──
    print('Part 4: Pre-attack analysis...')
    pre_attack_vol = {}
    pre_attack_lengths = {}
    for cid in row_order:
        turns = convos[cid]
        use_turns = turns[:-1] if labels[cid] == 'derailed' else turns
        valid = [t for t in use_turns if t['is_empty'] != 'True']
        pre_attack_lengths[cid] = len(valid)
        if len(valid) < 2:
            pre_attack_vol[cid] = None
            continue
        result = {}
        for signal, col in SIGNALS.items():
            traj = [float(t[col]) for t in valid if t.get(col, '') != '']
            if len(traj) < 2:
                for m in METRICS:
                    result[f'{signal}_{m}'] = float('nan')
                continue
            for m, v in compute_volatility(traj).items():
                result[f'{signal}_{m}'] = v
        pre_attack_vol[cid] = result

    dropped = sum(1 for v in pre_attack_vol.values() if v is None)
    pa_cids = [c for c in row_order if pre_attack_vol[c] is not None]
    pa_d = np.array([int(labels[c] == 'derailed') for c in pa_cids])
    pa_pages = [str(raw[c]['page_id']) for c in pa_cids]
    _, pa_groups = np.unique(pa_pages, return_inverse=True)
    pa_G, pa_N = len(set(pa_pages)), len(pa_cids)

    # Pre-attack without length control
    pa_results, pa_auc = [], []
    for signal in SIGNALS:
        for metric in METRICS:
            col = f'{signal}_{metric}'
            values = [pre_attack_vol[c][col] for c in pa_cids]
            y = np.array(values)
            rq2, rq3 = run_comparison(y, pa_d, pa_groups, pa_G, pa_N)
            meta = dict(signal=signal, metric=metric,
                        category=METRIC_CATEGORY[metric])
            if rq2 is None:
                pa_results.append(dict(**meta, skipped='NaN values'))
                continue
            pa_results.append(dict(**meta, **rq2))
            pa_auc.append(dict(**meta, **rq3))

    pa_testable = [r for r in pa_results if 'p_raw' in r]
    apply_holm(pa_testable, 'p_raw', 'p_holm', 'reject_holm')
    write_csv('pre_attack_comparison.csv', pa_testable)
    write_csv('pre_attack_auc.csv', pa_auc)

    # Pre-attack with length control
    pa_lens = np.array([float(pre_attack_lengths[c]) for c in pa_cids])
    pa_len_results = []
    for signal in SIGNALS:
        for metric in METRICS:
            col = f'{signal}_{metric}'
            values = [pre_attack_vol[c][col] for c in pa_cids]
            y = np.array(values)
            result = run_length_adjusted(y, pa_d, pa_lens, pa_groups, pa_G, pa_N)
            meta = dict(signal=signal, metric=metric,
                        category=METRIC_CATEGORY[metric])
            if result is None:
                pa_len_results.append(dict(**meta, skipped='NaN values'))
                continue
            pa_len_results.append(dict(**meta, **result))

    pa_len_testable = [r for r in pa_len_results if 'p_derailed' in r]
    apply_holm(pa_len_testable, 'p_derailed', 'p_holm_derailed', 'reject_holm_derailed')
    write_csv('pre_attack_length_adjusted.csv', pa_len_testable)

    # ── Part 5: Anger model validation ──
    print('Part 5: Anger validation...')
    baber = [float(r['anger_score']) for r in scores_rows
             if r['is_empty'] != 'True' and r['anger_score'] and r['emo_anger']]
    hartmann = [float(r['emo_anger']) for r in scores_rows
                if r['is_empty'] != 'True' and r['anger_score'] and r['emo_anger']]
    ba, ha = np.array(baber), np.array(hartmann)
    validation = dict(
        n_turns=len(baber),
        pearson_correlation=float(np.corrcoef(ba, ha)[0, 1]),
        spearman_correlation=float(np.corrcoef(rankdata(ba), rankdata(ha))[0, 1]),
        baber_mean=float(np.mean(ba)), baber_std=float(np.std(ba)),
        hartmann_mean=float(np.mean(ha)), hartmann_std=float(np.std(ha)),
    )
    write_csv('anger_validation.csv', [validation])

    # ── Summary ──
    pa_sig = sum(1 for r in pa_testable if r.get('reject_holm'))
    pa_len_sig = sum(1 for r in pa_len_testable if r.get('reject_holm_derailed'))
    print(f'\n=== Step 14 Summary ===')
    print(f'Full:           {len(full_results)} testable, {n_sig} significant')
    print(f'Length-adjusted: {len(testable_len)} testable, {n_sig_len} significant')
    print(f'Pre-attack:     {len(pa_testable)} testable, {pa_sig} significant (dropped {dropped})')
    print(f'PA + length:    {len(pa_len_testable)} testable, {pa_len_sig} significant')
    if full_auc:
        best = max(full_auc, key=lambda r: r['roc_auc'])
        print(f'Best full AUC: {best["signal"]}_{best["metric"]} = {best["roc_auc"]:.4f}')
    if pa_auc:
        best_pa = max(pa_auc, key=lambda r: r['roc_auc'])
        print(f'Best pre-attack AUC: {best_pa["signal"]}_{best_pa["metric"]} = {best_pa["roc_auc"]:.4f}')
    print(f'Anger validation: Pearson r={validation["pearson_correlation"]:.4f}')
    print(f'Output: {OUT}')


if __name__ == '__main__':
    main()
