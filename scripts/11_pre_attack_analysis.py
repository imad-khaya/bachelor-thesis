"""Step 11: Pre-attack sensitivity analysis.

Removes the attack turn (last turn) from each derailed conversation,
recomputes volatility, and reruns the Step 8B comparison. Tests whether
volatility differences exist before the attack occurs.

Stable conversations are unchanged. The same 4 metrics x 2 signals and
page-clustered OLS framework as Step 8B are used.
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
SCORED_CSV = ROOT / 'data/processed/cga_scored.csv'
VOLATILITY_CSV = ROOT / 'data/processed/cga_volatility.csv'
RAW = ROOT / 'data/raw/conversations-gone-awry-corpus/conversations.json'
STEP8B_RQ2 = ROOT / 'reports/step_8b/rq2_clustered_mean_comparisons.csv'
STEP8B_RQ3 = ROOT / 'reports/step_8b/rq3_descriptive_discrimination.csv'
OUT = ROOT / 'reports/step_11'
METRICS = ('population_sd', 'range', 'mean_absolute_change', 'maximum_shift')
SIGNALS = {'sentiment': 'polarity', 'anger': 'anger_score'}


def read_csv(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def write_csv(name, rows):
    with (OUT / name).open('x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def volatility(values):
    """Same formula as Step 7."""
    assert len(values) >= 2
    changes = [abs(b - a) for a, b in zip(values, values[1:])]
    return dict(zip(METRICS, (statistics.pstdev(values), max(values) - min(values),
                              statistics.mean(changes), max(changes))))


def main():
    if OUT.exists():
        raise SystemExit('Step 11 outputs already exist.')

    csv.field_size_limit(10_000_000)

    # Load data
    scored_rows = read_csv(SCORED_CSV)
    orig_volatility = read_csv(VOLATILITY_CSV)
    raw = json.loads(RAW.read_text(encoding='utf-8'))
    step8b_rq2 = {(r['signal'], r['measure']): r for r in read_csv(STEP8B_RQ2)}
    step8b_rq3 = {(r['signal'], r['measure']): r for r in read_csv(STEP8B_RQ3)}

    # Group scored turns by conversation
    convos = defaultdict(list)
    for r in scored_rows:
        convos[r['conversation_id']].append(r)
    assert len(convos) == 3342
    labels = {cid: turns[0]['label'] for cid, turns in convos.items()}
    assert Counter(labels.values()) == {'stable': 1665, 'derailed': 1677}

    # Page clustering (same ordering as Step 8B)
    row_order = [r['conversation_id'] for r in orig_volatility]
    page_ids = [str(raw[cid]['page_id']) for cid in row_order]
    _, groups = np.unique(page_ids, return_inverse=True)
    G = len(set(page_ids))
    N = len(row_order)
    assert G == 1701

    # ── Part 1: Attack-turn dominance ──
    total_derailed = 0
    max_anger_on_attack = 0
    min_sentiment_on_attack = 0
    for cid in row_order:
        if labels[cid] != 'derailed':
            continue
        total_derailed += 1
        turns = convos[cid]
        scored = [(i, float(t['anger_score']), float(t['polarity']))
                  for i, t in enumerate(turns)
                  if t['anger_score'] != '' and t['polarity'] != '']
        if not scored:
            continue
        attack_idx = len(turns) - 1
        if max(scored, key=lambda x: x[1])[0] == attack_idx:
            max_anger_on_attack += 1
        if min(scored, key=lambda x: x[2])[0] == attack_idx:
            min_sentiment_on_attack += 1
    assert total_derailed == 1677

    attack_dominance = dict(
        total_derailed=total_derailed,
        max_anger_on_attack=max_anger_on_attack,
        max_anger_pct=max_anger_on_attack / total_derailed * 100,
        min_sentiment_on_attack=min_sentiment_on_attack,
        min_sentiment_pct=min_sentiment_on_attack / total_derailed * 100,
    )

    # ── Part 2: Compute pre-attack volatility ──
    pre_attack_vol = {}
    pre_attack_turns_count = {}

    for cid in row_order:
        turns = convos[cid]
        # Remove last turn for derailed conversations (the attack turn)
        use_turns = turns[:-1] if labels[cid] == 'derailed' else turns
        valid = [t for t in use_turns
                 if t['anger_score'] != '' and t['polarity'] != '']
        pre_attack_turns_count[cid] = len(valid)
        assert len(valid) >= 2, f'{cid}: < 2 scored turns after trimming'

        result = {}
        for signal, col in SIGNALS.items():
            vol = volatility([float(t[col]) for t in valid])
            for metric in METRICS:
                result[f'{signal}_{metric}'] = vol[metric]
        pre_attack_vol[cid] = result

    # Sanity: stable conversations should match Step 7 exactly
    orig_vol_map = {r['conversation_id']: r for r in orig_volatility}
    for cid in row_order:
        if labels[cid] != 'stable':
            continue
        for signal in SIGNALS:
            for metric in METRICS:
                key = f'{signal}_{metric}'
                assert math.isclose(pre_attack_vol[cid][key],
                                    float(orig_vol_map[cid][key]),
                                    rel_tol=1e-10)

    # ── Part 3: Statistical comparison (without length control) ──
    d = np.array([int(labels[cid] == 'derailed') for cid in row_order])
    n_d, n_s = int(d.sum()), int((1 - d).sum())
    X = np.column_stack((np.ones(N), d))

    rq2_nolen = []
    rq3_nolen = []
    for signal in SIGNALS:
        for metric in METRICS:
            key = f'{signal}_{metric}'
            y = np.array([pre_attack_vol[cid][key] for cid in row_order])

            fit = OLS(y, X, missing='raise').fit(
                cov_type='cluster', use_t=True,
                cov_kwds={'groups': groups, 'use_correction': True,
                          'df_correction': True})
            delta = float(fit.params[1])

            # Sanity: beta = mean difference
            assert math.isclose(delta,
                                float(np.mean(y[d == 1]) - np.mean(y[d == 0])),
                                rel_tol=1e-10)

            orig_beta = float(step8b_rq2[(signal, metric)]['mean_difference'])
            orig_auc = float(step8b_rq3[(signal, metric)]['roc_auc'])

            rq2_nolen.append(dict(
                signal=signal, measure=metric,
                original_beta=orig_beta,
                pre_attack_beta=delta,
                pre_attack_se=float(fit.bse[1]),
                pre_attack_t=float(fit.tvalues[1]),
                pre_attack_p_raw=float(fit.pvalues[1]),
            ))

            # AUC
            ranks = rankdata(y, method='average')
            u_d = float(ranks[d == 1].sum() - n_d * (n_d + 1) / 2)
            auc = u_d / (n_d * n_s)
            rq3_nolen.append(dict(
                signal=signal, measure=metric,
                original_auc=orig_auc,
                pre_attack_auc=auc,
                pre_attack_rank_biserial=2 * auc - 1,
                auc_change=auc - orig_auc,
            ))

    # Holm correction
    raw_p = np.array([r['pre_attack_p_raw'] for r in rq2_nolen])
    reject, adj_p, _, _ = multipletests(raw_p, alpha=0.05, method='holm')
    for i, r in enumerate(rq2_nolen):
        r['pre_attack_p_holm'] = float(adj_p[i])
        r['reject_holm_0_05'] = bool(reject[i])

    # ── Part 4: With length control ──
    pre_attack_length = np.array([float(pre_attack_turns_count[cid])
                                  for cid in row_order])
    X_len = np.column_stack((np.ones(N), d, pre_attack_length))

    rq2_len = []
    for signal in SIGNALS:
        for metric in METRICS:
            key = f'{signal}_{metric}'
            y = np.array([pre_attack_vol[cid][key] for cid in row_order])
            fit = OLS(y, X_len, missing='raise').fit(
                cov_type='cluster', use_t=True,
                cov_kwds={'groups': groups, 'use_correction': True,
                          'df_correction': True})
            nolen = [r for r in rq2_nolen
                     if r['signal'] == signal and r['measure'] == metric][0]
            rq2_len.append(dict(
                signal=signal, measure=metric,
                pre_attack_beta_nolen=nolen['pre_attack_beta'],
                pre_attack_beta_len=float(fit.params[1]),
                pre_attack_se_len=float(fit.bse[1]),
                pre_attack_t_len=float(fit.tvalues[1]),
                pre_attack_p_raw_len=float(fit.pvalues[1]),
                length_beta2=float(fit.params[2]),
            ))

    raw_p_len = np.array([r['pre_attack_p_raw_len'] for r in rq2_len])
    reject_len, adj_p_len, _, _ = multipletests(raw_p_len, alpha=0.05, method='holm')
    for i, r in enumerate(rq2_len):
        r['pre_attack_p_holm_len'] = float(adj_p_len[i])
        r['reject_holm_0_05_len'] = bool(reject_len[i])

    # ── Part 5: Save pre-attack volatility values ──
    pa_vol_rows = []
    for cid in row_order:
        row = dict(conversation_id=cid, label=labels[cid],
                   pre_attack_scored_turns=pre_attack_turns_count[cid])
        row.update({f'{signal}_{metric}': pre_attack_vol[cid][f'{signal}_{metric}']
                    for signal in SIGNALS for metric in METRICS})
        pa_vol_rows.append(row)

    # ── Write outputs ──
    OUT.mkdir(parents=True)
    write_csv('attack_dominance.csv', [attack_dominance])
    write_csv('pre_attack_descriptive.csv',
              [dict(signal=s, measure=m,
                    stable_mean=statistics.mean([pre_attack_vol[c][f'{s}_{m}']
                                                 for c in row_order if labels[c] == 'stable']),
                    derailed_mean=statistics.mean([pre_attack_vol[c][f'{s}_{m}']
                                                   for c in row_order if labels[c] == 'derailed']))
               for s in SIGNALS for m in METRICS])
    write_csv('pre_attack_rq2_no_length.csv', rq2_nolen)
    write_csv('pre_attack_rq3_auc.csv', rq3_nolen)
    write_csv('pre_attack_rq2_with_length.csv', rq2_len)
    write_csv('pre_attack_volatility.csv', pa_vol_rows)

    # Length descriptives
    stable_len = pre_attack_length[d == 0].tolist()
    derailed_len = pre_attack_length[d == 1].tolist()
    pa_length_desc = []
    for name, vals in [('stable', stable_len), ('derailed', derailed_len)]:
        q1, q2, q3 = statistics.quantiles(vals, n=4, method='inclusive')
        pa_length_desc.append(dict(group=name, n=len(vals),
                                   mean=statistics.mean(vals), median=q2,
                                   population_sd=statistics.pstdev(vals),
                                   q1=q1, q3=q3, minimum=min(vals), maximum=max(vals)))
    write_csv('pre_attack_length.csv', pa_length_desc)

    # Summary
    sig_nolen = sum(reject)
    sig_len = sum(reject_len)
    best_pa = max(rq3_nolen, key=lambda r: r['pre_attack_auc'])
    print(f'Step 11 complete.')
    print(f'  Attack dominance: max anger on attack in '
          f'{max_anger_on_attack}/{total_derailed} ({max_anger_on_attack/total_derailed*100:.1f}%)')
    print(f'  Pre-attack (no length): {sig_nolen}/8 significant')
    print(f'  Pre-attack (with length): {sig_len}/8 significant')
    print(f'  Best pre-attack AUC: {best_pa["signal"]} {best_pa["measure"]} = '
          f'{best_pa["pre_attack_auc"]:.4f}')
    print(f'  Output: {OUT}')


if __name__ == '__main__':
    main()
