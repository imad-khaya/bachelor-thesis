# Step 8B: Statistical evaluation of emotional volatility

## Scope and approved methodology

Retained all 3,342 conversations (1,665 stable; 1,677 derailed), with equal conversation weights. Joined page metadata by exact conversation ID: 1,701 page clusters. No exclusions or changes to scores, volatility formulas, datasets or earlier results. The user approved the methodology in `step_8b_dependence_review.md` before this run.

RQ2 uses eight separate OLS calculations: `volatility = intercept + beta * derailed_indicator + residual`, where stable=0 and derailed=1. Beta is the derailed-minus-stable mean difference, matching Step 8A. No other covariates, interactions, page fixed effects, or models were added.

Standard errors use page-clustered CRV1 sandwich covariance. Its finite-sample multiplier is `G/(G-1) * (N-1)/(N-k)` = 1.000887812610, with G=1,701, N=3,342 and k=2. Tests use `t = beta / SE`, two-sided Student t p-values with G-1=1,700 degrees of freedom, alpha=0.05, and Holm adjustment across all eight RQ2 tests. [Implementation reference](https://www.statsmodels.org/stable/generated/statsmodels.regression.linear_model.RegressionResults.get_robustcov_results.html).

RQ3 uses the original score direction, derailed as positive, and half credit for ties. AUC compares all derailed-stable combinations, not just matched pairs. Unpaired rank-biserial correlation is `2*AUC - 1`. These convey the same ordering, not independent evidence. No Mann-Whitney/Wilcoxon tests, AUC confidence intervals, comparisons between AUCs, or robustness analyses were run.

## RQ2: Mean differences with page-clustered uncertainty

Positive differences mean higher volatility in derailed conversations. Raw and Holm-adjusted p-values use scientific notation to avoid displaying very small values as zero. CSVs retain full precision.

| Signal | Measure | Mean difference | Clustered SE | Raw p | Holm p | Reject at 0.05 after Holm? |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| sentiment | Population SD | +0.024925 | 0.004505 | 3.6382e-08 | 1.0915e-07 | Yes |
| sentiment | Range | +0.076272 | 0.012735 | 2.5684e-09 | 1.0274e-08 | Yes |
| sentiment | Mean absolute change | +0.013663 | 0.006827 | 4.5502e-02 | 4.5502e-02 | Yes |
| sentiment | Maximum shift | +0.052403 | 0.011526 | 5.8364e-06 | 1.1673e-05 | Yes |
| anger | Population SD | +0.027381 | 0.000887 | 2.3197e-166 | 1.6238e-165 | Yes |
| anger | Range | +0.085464 | 0.002592 | 1.0100e-184 | 8.0797e-184 | Yes |
| anger | Mean absolute change | +0.023824 | 0.001162 | 1.3456e-83 | 6.7282e-83 | Yes |
| anger | Maximum shift | +0.062910 | 0.002323 | 1.3569e-134 | 8.1417e-134 | Yes |

8 of the eight mean comparisons reject the null of equal group means after Holm correction. This is evidence about mean differences under the stated assumptions, not causation or the practical importance of a difference. Failure to reject would not establish that groups are equivalent.

## RQ3: Descriptive discrimination

| Signal | Measure | Pooled ROC AUC | Unpaired rank-biserial |
| --- | --- | ---: | ---: |
| sentiment | Population SD | 0.560357 | +0.120714 |
| sentiment | Range | 0.561475 | +0.122949 |
| sentiment | Mean absolute change | 0.523180 | +0.046359 |
| sentiment | Maximum shift | 0.544899 | +0.089798 |
| anger | Population SD | 0.785526 | +0.571053 |
| anger | Range | 0.793785 | +0.587570 |
| anger | Mean absolute change | 0.702847 | +0.405693 |
| anger | Maximum shift | 0.755599 | +0.511198 |

**Highest observed AUC: anger Range, AUC=0.793785.** This is an observed point-estimate ordering only. It does not show statistical superiority over other measures or predictive generalization. AUC is a ranking probability, not classification accuracy. No threshold was selected and no classifier was trained.

## Independent verification and execution

Python 3.13.7, NumPy 2.5.3, SciPy 1.18.1, statsmodels 0.15.0, mpmath 1.3.0. Dependencies are isolated in `.cache/step_8b_dependencies`; exact versions are saved in `requirements.txt`. No random seed is needed.

- All eight coefficients match direct group mean differences and Step 8A.
- All eight clustered SEs match an independent scalar formula: for each page, sum derailed residuals/n_D minus stable residuals/n_S, square these page sums, sum over pages and multiply by the approved correction; take the square root.
- All eight t statistics and p-values match a separate calculation using the direct SE and the regularized incomplete beta function at 70-digit precision. P-values are checked using relative tolerance 1e-9 and absolute tolerance 1e-300.
- All eight Holm adjustments match an explicit sorted step-down calculation.
- All eight AUCs and rank-biserial values match direct enumeration of cross-group wins, ties and losses, independently of the average-rank calculation.
- CSV read-back retained every result. Hash checks confirm that all pre-existing files under `data/`, `reports/` and `.docs/` were unchanged during computation.

## Limitations

Page clustering allows within-page dependence, including all known complete pairs, but assumes independent pages. Cross-page speaker dependence was not assessed. The covariance correction changes uncertainty, not the mean difference; it does not adjust for topic, conversation length, annotation round, or nonrandom filtering. This is an overall conversation-weighted comparison, not a matched-pair or within-page effect.

All attack turns are included, so these findings do not establish pre-attack prediction. Model errors, sarcasm, anger calibration, 332 truncated-input scores and 134 gaps bridged over empty turns remain limitations. The cleaned corpus is not a random sample of all online conversations. RQ3 values are descriptive and have no uncertainty estimates; the measure with the highest observed AUC is not established as universally best.

## Files and reproduction

- `scripts/evaluate_cga_volatility.py`: approved analysis, independent verification and report generation.
- `reports/step_8b/rq2_clustered_mean_comparisons.csv`: differences, clustered SEs, t statistics, df, raw/adjusted p-values and decisions.
- `reports/step_8b/rq3_descriptive_discrimination.csv`: pooled AUC and unpaired rank-biserial estimates.
- `reports/step_8b/run.json`: approved settings, versions, checks and file hashes.
- `reports/step_8b/requirements.txt`: exact dependency versions.
- `.docs/step_8b_statistical_evaluation.md`: this report.

Run `.\.venv\Scripts\python.exe scripts/evaluate_cga_volatility.py` from the project root. The runner refuses to overwrite an existing Step 8B output folder. To recreate the isolated dependencies on a fresh setup, use `.\.venv\Scripts\python.exe -m pip install --target .cache/step_8b_dependencies --no-deps -r reports/step_8b/requirements.txt`.

## Short plain-language summary

We kept every conversation and allowed conversations from the same Wikipedia page to be related. 8 of eight mean differences meet the approved significance threshold after correcting for eight tests. anger Range has the highest observed AUC (0.7938) in this dataset. This does not prove it is better than the other measures or that it predicts future attacks. All independent checks passed; existing datasets and results were preserved.
