"""Step 8B: approved page-clustered OLS tests and descriptive rank separation."""
import csv
import hashlib
import importlib.metadata
import json
import math
import platform
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.cache/step_8b_dependencies'))
import mpmath as mp
import numpy as np
import scipy
from scipy.stats import rankdata
import statsmodels
from statsmodels.regression.linear_model import OLS
from statsmodels.stats.multitest import multipletests

SOURCE = ROOT/'data/processed/cga_volatility.csv'
RAW = ROOT/'data/raw/conversations-gone-awry-corpus/conversations.json'
OUT = ROOT/'reports/step_8b'
METRICS = {'population_sd':'Population SD', 'range':'Range',
           'mean_absolute_change':'Mean absolute change', 'maximum_shift':'Maximum shift'}


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def read_csv(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def write_csv(name, rows):
    with (OUT/name).open('x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def close(a, b, rel=1e-10, absolute=1e-13):
    assert math.isclose(float(a), float(b), rel_tol=rel, abs_tol=absolute), (a,b)


def main():
    if OUT.exists():
        raise SystemExit('Step 8B outputs already exist; refusing to overwrite.')
    paths = [p for folder in ('data','reports','.docs') for p in (ROOT/folder).rglob('*') if p.is_file()]
    before = {p.relative_to(ROOT).as_posix():sha(p) for p in paths}
    review = json.loads((ROOT/'.docs/step_8b_dependence_review.json').read_text(encoding='utf-8'))
    assert sha(SOURCE) == review['input_sha256']['membership']
    assert sha(RAW) == review['input_sha256']['metadata']
    rows = read_csv(SOURCE)
    raw = json.loads(RAW.read_text(encoding='utf-8'))
    assert len(rows) == len({r['conversation_id'] for r in rows}) == 3342
    assert Counter(r['label'] for r in rows) == {'stable':1665,'derailed':1677}
    page_ids = []
    for r in rows:
        metadata = raw[r['conversation_id']]
        assert r['label'] == ('derailed' if metadata['conversation_has_personal_attack'] else 'stable')
        assert metadata['page_id'] is not None
        page_ids.append(str(metadata['page_id']))
    _, groups = np.unique(page_ids, return_inverse=True)
    G, N, k = len(set(page_ids)), len(rows), 2
    assert G == 1701
    df = G-1
    correction = G/(G-1)*(N-1)/(N-k)
    d = np.array([int(r['label']=='derailed') for r in rows])
    X = np.column_stack((np.ones(N), d))
    n_d, n_s = int(d.sum()), int((1-d).sum())
    previous = {(r['signal'],r['measure']):float(r['mean_difference'])
                for r in read_csv(ROOT/'reports/step_8a/descriptive_differences.csv')}
    rq2, rq3, checks = [], [], []
    mp.mp.dps = 70
    for signal in ('sentiment','anger'):
        for metric in METRICS:
            y = np.array([float(r[f'{signal}_{metric}']) for r in rows])
            assert np.all(np.isfinite(y))
            fit = OLS(y, X, missing='raise').fit(cov_type='cluster', use_t=True,
                    cov_kwds={'groups':groups, 'use_correction':True, 'df_correction':True})
            assert fit.nobs == N and fit.df_resid_inference == df and fit.use_t
            delta, se, t, p = map(float, (fit.params[1], fit.bse[1], fit.tvalues[1], fit.pvalues[1]))
            stable, derailed = y[d==0], y[d==1]
            mean_s, mean_d = statistics.mean(stable.tolist()), statistics.mean(derailed.tolist())
            close(delta, mean_d-mean_s)
            close(delta, previous[signal,metric])
            # Independent scalar formula for the slope's cluster sandwich variance:
            # sum residual/n_D in D minus sum residual/n_S in S, then square per page.
            influence = defaultdict(list)
            for value, is_d, page in zip(y, d, page_ids):
                influence[page].append((float(value)-mean_d)/n_d if is_d else -(float(value)-mean_s)/n_s)
            variance = correction * math.fsum(math.fsum(v)**2 for v in influence.values())
            ref_se = math.sqrt(variance)
            ref_t = (mean_d-mean_s)/ref_se
            ref_p = float(mp.betainc(mp.mpf(df)/2, mp.mpf('0.5'), 0,
                                    mp.mpf(df)/(df+mp.mpf(ref_t)**2), regularized=True))
            close(se, ref_se)
            close(t, ref_t)
            close(p, ref_p, rel=1e-9, absolute=1e-300)
            rq2.append(dict(signal=signal, measure=metric, n_stable=n_s, n_derailed=n_d,
                            page_clusters=G, mean_difference=delta, clustered_standard_error=se,
                            t_statistic=t, degrees_of_freedom=df, p_raw=p))
            # Average ranks count ties as half without calling any rank hypothesis test.
            ranks = rankdata(y, method='average')
            u_d = float(ranks[d==1].sum()-n_d*(n_d+1)/2)
            auc = u_d/(n_d*n_s)
            rb = 2*auc-1
            # Independently enumerate every cross-group pair; no original-pair restriction.
            wins = sum(int(np.count_nonzero(v > stable)) for v in derailed)
            ties = sum(int(np.count_nonzero(v == stable)) for v in derailed)
            losses = n_d*n_s-wins-ties
            close(auc, (wins+0.5*ties)/(n_d*n_s), absolute=1e-15)
            close(rb, (wins-losses)/(n_d*n_s), absolute=1e-15)
            rq3.append(dict(signal=signal, measure=metric, n_stable=n_s, n_derailed=n_d,
                            roc_auc=auc, rank_biserial=rb))
            checks.append(dict(signal=signal, measure=metric, mean_matches_step8a=True,
                               cluster_se_direct_formula=True, t_and_p_high_precision=True,
                               auc_and_rank_biserial_direct_pairs=True, cross_group_ties=ties))
    raw_p = np.array([r['p_raw'] for r in rq2])
    reject, adjusted, _, _ = multipletests(raw_p, alpha=.05, method='holm')
    order = sorted(range(8), key=lambda i:raw_p[i])
    manual = [0.0]*8
    running = 0.0
    for position, index in enumerate(order):
        running = max(running, (8-position)*float(raw_p[index]))
        manual[index] = min(1.0,running)
    for i, r in enumerate(rq2):
        close(adjusted[i], manual[i], rel=1e-12, absolute=1e-300)
        assert bool(reject[i]) == (manual[i] <= .05)
        r.update(p_holm=float(adjusted[i]), reject_holm_0_05=bool(reject[i]))
    best_auc = max(r['roc_auc'] for r in rq3)
    highest = [r for r in rq3 if r['roc_auc']==best_auc]
    OUT.mkdir(parents=True)
    write_csv('rq2_clustered_mean_comparisons.csv', rq2)
    write_csv('rq3_descriptive_discrimination.csv', rq3)
    # Check serialization retains full precision and all eight measures.
    for name, expected in [('rq2_clustered_mean_comparisons.csv',rq2),('rq3_descriptive_discrimination.csv',rq3)]:
        saved = read_csv(OUT/name)
        assert len(saved) == len(expected) == 8
        for a,b in zip(expected,saved):
            assert all(str(v)==b[key] for key,v in a.items())
    after = {p.relative_to(ROOT).as_posix():sha(p) for p in paths}
    assert before == after, 'Pre-existing data or results changed.'
    packages = ['numpy','scipy','statsmodels','pandas','patsy','python-dateutil','six','mpmath','packaging']
    versions = {p:importlib.metadata.version(p) for p in packages}
    (OUT/'requirements.txt').write_text('\n'.join(f'{p}=={v}' for p,v in versions.items())+'\n',encoding='utf-8')
    meta = dict(step='8B', completed_utc=datetime.now(timezone.utc).isoformat(),
                input=SOURCE.relative_to(ROOT).as_posix(), metadata_input=RAW.relative_to(ROOT).as_posix(),
                python=platform.python_version(), packages=versions, script_sha256=sha(Path(__file__)),
                conversations=N, stable=n_s, derailed=n_d, clusters=G, excluded_conversations=0,
                rq2=dict(model='OLS with intercept and derailed indicator only; equal conversation weights',
                         contrast='derailed mean minus stable mean', clustering='page_id',
                         covariance='CRV1 cluster sandwich', correction_formula='G/(G-1)*(N-1)/(N-k)',
                         correction=correction, k=k, inference='two-sided Student t', df=df,
                         alpha=.05, multiplicity='Holm across all 8 p-values'),
                rq3=dict(positive='derailed', direction='higher original score -> derailed',
                         auc='(wins + 0.5*ties)/(n_derailed*n_stable), pooled across all cross-group combinations',
                         rank_biserial='2*AUC-1; unpaired', highest_observed=[r['signal']+'_'+r['measure'] for r in highest],
                         uncertainty='no confidence intervals or comparisons of AUCs'),
                verification=dict(status='PASS', checks=checks, holm_independent=True, csv_readback=True,
                                  numeric_tolerance='relative 1e-10/absolute 1e-13; p relative 1e-9/absolute 1e-300',
                                  p_reference='mpmath regularized incomplete beta, 70 decimal digits'),
                random_seed='not applicable; no resampling or stochastic calculations',
                prior_files_sha256_before=before, prior_files_sha256_after=after,
                output_sha256={p.name:sha(p) for p in OUT.iterdir() if p.is_file()})
    (OUT/'run.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf-8')
    names = '; '.join(r['signal']+' '+METRICS[r['measure']] for r in highest)
    significant = sum(reject)
    lines = ['# Step 8B: Statistical evaluation of emotional volatility', '',
             '## Scope and approved methodology', '',
             'Retained all 3,342 conversations (1,665 stable; 1,677 derailed), with equal conversation weights. '
             'Joined page metadata by exact conversation ID: 1,701 page clusters. No exclusions or changes to scores, '
             'volatility formulas, datasets or earlier results. The user approved the methodology in '
             '`step_8b_dependence_review.md` before this run.', '',
             'RQ2 uses eight separate OLS calculations: `volatility = intercept + beta * derailed_indicator + residual`, '
             'where stable=0 and derailed=1. Beta is the derailed-minus-stable mean difference, matching Step 8A. '
             'No other covariates, interactions, page fixed effects, or models were added.', '',
             'Standard errors use page-clustered CRV1 sandwich covariance. Its finite-sample multiplier is '
             f'`G/(G-1) * (N-1)/(N-k)` = {correction:.12f}, with G=1,701, N=3,342 and k=2. '
             'Tests use `t = beta / SE`, two-sided Student t p-values with G-1=1,700 degrees of freedom, '
             'alpha=0.05, and Holm adjustment across all eight RQ2 tests. '
             '[Implementation reference](https://www.statsmodels.org/stable/generated/statsmodels.regression.linear_model.RegressionResults.get_robustcov_results.html).', '',
             'RQ3 uses the original score direction, derailed as positive, and half credit for ties. '
             'AUC compares all derailed-stable combinations, not just matched pairs. Unpaired rank-biserial correlation '
             'is `2*AUC - 1`. These convey the same ordering, not independent evidence. '
             'No Mann-Whitney/Wilcoxon tests, AUC confidence intervals, comparisons between AUCs, or robustness analyses were run.', '',
             '## RQ2: Mean differences with page-clustered uncertainty', '',
             'Positive differences mean higher volatility in derailed conversations. Raw and Holm-adjusted '
             'p-values use scientific notation to avoid displaying very small values as zero. CSVs retain full precision.', '',
             '| Signal | Measure | Mean difference | Clustered SE | Raw p | Holm p | Reject at 0.05 after Holm? |',
             '| --- | --- | ---: | ---: | ---: | ---: | --- |']
    for r in rq2:
        lines.append(f"| {r['signal']} | {METRICS[r['measure']]} | {r['mean_difference']:+.6f} | "
                     f"{r['clustered_standard_error']:.6f} | {r['p_raw']:.4e} | {r['p_holm']:.4e} | "
                     f"{'Yes' if r['reject_holm_0_05'] else 'No'} |")
    lines += ['', f'{significant} of the eight mean comparisons reject the null of equal group means after Holm correction. '
              'This is evidence about mean differences under the stated assumptions, not causation or the practical importance of a difference. '
              'Failure to reject would not establish that groups are equivalent.', '',
              '## RQ3: Descriptive discrimination', '',
              '| Signal | Measure | Pooled ROC AUC | Unpaired rank-biserial |',
              '| --- | --- | ---: | ---: |']
    for r in rq3:
        lines.append(f"| {r['signal']} | {METRICS[r['measure']]} | {r['roc_auc']:.6f} | {r['rank_biserial']:+.6f} |")
    lines += ['', f'**Highest observed AUC: {names}, AUC={best_auc:.6f}.** '
              'This is an observed point-estimate ordering only. It does not show statistical superiority over other measures '
              'or predictive generalization. AUC is a ranking probability, not classification accuracy. '
              'No threshold was selected and no classifier was trained.', '',
              '## Independent verification and execution', '',
              f'Python {platform.python_version()}, NumPy {np.__version__}, SciPy {scipy.__version__}, '
              f'statsmodels {statsmodels.__version__}, mpmath {mp.__version__}. Dependencies are isolated in '
              '`.cache/step_8b_dependencies`; exact versions are saved in `requirements.txt`. No random seed is needed.', '',
              '- All eight coefficients match direct group mean differences and Step 8A.',
              '- All eight clustered SEs match an independent scalar formula: for each page, sum derailed residuals/n_D '
              'minus stable residuals/n_S, square these page sums, sum over pages and multiply by the approved correction; take the square root.',
              '- All eight t statistics and p-values match a separate calculation using the direct SE and the regularized incomplete beta function at 70-digit precision. '
              'P-values are checked using relative tolerance 1e-9 and absolute tolerance 1e-300.',
              '- All eight Holm adjustments match an explicit sorted step-down calculation.',
              '- All eight AUCs and rank-biserial values match direct enumeration of cross-group wins, ties and losses, independently of the average-rank calculation.',
              '- CSV read-back retained every result. Hash checks confirm that all pre-existing files under `data/`, `reports/` and `.docs/` were unchanged during computation.', '',
              '## Limitations', '',
              'Page clustering allows within-page dependence, including all known complete pairs, but assumes independent pages. '
              'Cross-page speaker dependence was not assessed. The covariance correction changes uncertainty, not the mean difference; '
              'it does not adjust for topic, conversation length, annotation round, or nonrandom filtering. '
              'This is an overall conversation-weighted comparison, not a matched-pair or within-page effect.', '',
              'All attack turns are included, so these findings do not establish pre-attack prediction. '
              'Model errors, sarcasm, anger calibration, 332 truncated-input scores and 134 gaps bridged over empty turns remain limitations. '
              'The cleaned corpus is not a random sample of all online conversations. RQ3 values are descriptive and have no uncertainty estimates; '
              'the measure with the highest observed AUC is not established as universally best.', '',
              '## Files and reproduction', '',
              '- `scripts/evaluate_cga_volatility.py`: approved analysis, independent verification and report generation.',
              '- `reports/step_8b/rq2_clustered_mean_comparisons.csv`: differences, clustered SEs, t statistics, df, raw/adjusted p-values and decisions.',
              '- `reports/step_8b/rq3_descriptive_discrimination.csv`: pooled AUC and unpaired rank-biserial estimates.',
              '- `reports/step_8b/run.json`: approved settings, versions, checks and file hashes.',
              '- `reports/step_8b/requirements.txt`: exact dependency versions.',
              '- `.docs/step_8b_statistical_evaluation.md`: this report.', '',
              'Run `.\\.venv\\Scripts\\python.exe scripts/evaluate_cga_volatility.py` from the project root. '
              'The runner refuses to overwrite an existing Step 8B output folder. To recreate the isolated dependencies on a fresh setup, use '
              '`.\\.venv\\Scripts\\python.exe -m pip install --target .cache/step_8b_dependencies --no-deps -r reports/step_8b/requirements.txt`.', '',
              '## Short plain-language summary', '',
              f'We kept every conversation and allowed conversations from the same Wikipedia page to be related. '
              f'{significant} of eight mean differences meet the approved significance threshold after correcting for eight tests. '
              f'{names} has the highest observed AUC ({best_auc:.4f}) in this dataset. '
              'This does not prove it is better than the other measures or that it predicts future attacks. '
              'All independent checks passed; existing datasets and results were preserved.', '']
    (ROOT/'.docs/step_8b_statistical_evaluation.md').write_text('\n'.join(lines),encoding='utf-8')
    print(json.dumps({'rq2':rq2,'rq3':rq3,'highest_observed':names},indent=2))
    print('Step 8B complete; all independent checks passed.')


if __name__ == '__main__':
    main()
