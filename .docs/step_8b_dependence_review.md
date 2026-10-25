# Step 8B preparation: dependence review

## Scope

Reviewed `pair_id` and `page_id` in the original CGA conversation metadata,
joined by exact conversation ID to the 3,342 retained IDs and labels. Checked
excluded partners against the existing Step 2A ordering review. No volatility
values were analyzed, no statistical tests, effect sizes or AUCs were calculated,
and no conversations or dataset files were changed.

## 1. Complete matched pairs

There are **1,394 complete pairs**, covering 2,788 conversations. Every pair:

- Contains exactly one stable and one derailed conversation.
- Has reciprocal links: A names B as its partner and B names A.
- Belongs to the same Wikipedia `page_id` and annotation round.
- Is disjoint from other pairs: no retained conversation belongs to two pairs.

| Annotation round | Complete pairs | Stable conversations | Derailed conversations |
| --- | ---: | ---: | ---: |
| 2018 | 283 | 283 | 283 |
| 2019 | 1,111 | 1,111 | 1,111 |
| Total | 1,394 | 1,394 | 1,394 |

Pairs occupy **1,246 pages**. Of these, 1,149 pages have one pair and **97 pages
have multiple pairs**. The maximum is eight complete pairs on one page. All
known complete-pair links are therefore contained within pages; none crosses pages.
The original CGA study deliberately selected on-track counterparts from the
same talk page. [CGA paper](https://www.cs.cornell.edu/~cristian/Conversations_gone_awry_files/conversations_gone_awry.pdf)

## 2. Unmatched retained conversations

The remaining **554 conversations** are unmatched only within the cleaned
dataset. Every partner exists in the raw metadata, links back reciprocally,
has the opposite outcome label, and comes from the same page. All 554 partners
were classified `QUESTIONABLE` in Step 2A and were not included in Step 2B.
No new exclusion happened during this review.

| Annotation round | Stable | Derailed | Total |
| --- | ---: | ---: | ---: |
| 2018 | 108 | 92 | 200 |
| 2019 | 163 | 191 | 354 |
| Total | 271 | 283 | 554 |

Recorded partner-ordering problems are missing reply targets (361), ambiguous
timestamp ties (196), and self-replies (32). These counts overlap because one
partner may have more than one problem. The evidence does not establish that
losing partners was statistically random.

The unmatched conversations occupy **521 pages**:

- 448 are the only retained conversation on their page.
- 91 share 66 pages with retained complete pairs.
- The other 15 share seven pages with other unmatched conversations, but no complete pair.

## 3. Shared Wikipedia pages

| Retained conversations per page | Pages | Conversations |
| --- | ---: | ---: |
| One | 448 | 448 |
| Two | 1,112 | 2,224 |
| Three or more | 141 | 670 |
| Total | 1,701 | 3,342 |

There are **1,253 pages with multiple conversations**, containing **2,894
conversations**. The maximum is 18 conversations on one page. All 1,253
multi-conversation pages contain both labels. The 448 singleton pages comprise
221 stable-only pages and 227 derailed-only pages.

Sharing a page can mean sharing topic, context and participants. Metadata alone
does not measure the strength of statistical dependence, but it makes treating
every conversation as unrelated an unsupported assumption. Treating pairs as
independent is also insufficient because 97 pages contain multiple pairs.
Clustering by page would encompass both the observed pair links and broader
within-page sharing. It would still assume independence between pages; shared
speakers or other cross-page connections were not examined in this focused review.

## 4. Simple options and tradeoffs

| Option | RQ2 | RQ3 | Main tradeoff |
| --- | --- | --- | --- |
| All conversations; page-clustered mean comparison | Test the existing derailed-minus-stable mean difference for each measure, accounting for dependence within pages | Report pooled empirical AUC and unpaired rank-biserial point estimates descriptively | Keeps all 3,342 conversations and the Step 8A conversation weighting; changes the proposed RQ2 target from rank separation to mean differences |
| All conversations; page-cluster bootstrap | Resample whole pages, retaining their conversations together; estimate uncertainty for an approved mean or rank-based contrast | Can estimate uncertainty for pooled AUC/rank-biserial values using the same page samples | Keeps the data, but needs extra decisions on the target, interval/test construction, repetitions and seed; no need to add this unless uncertainty for RQ3 is required |
| Complete-pair analysis with page-aware uncertainty | Compare within-pair differences, while allowing pairs on the same page to be dependent | Describes discrimination within matched pairs, or pooled AUC in that restricted subset; these are different targets | Uses 2,788 conversations for that analysis, leaving 554 outside it; changes the target population and weighting and needs explicit approval |

Ordinary Mann-Whitney p-values on all rows are not recommended under an
unexamined independence assumption. Ordinary paired Wilcoxon is not an automatic
solution either: it assumes independent paired differences and, for its usual
location interpretation, symmetry of their distribution. Shared pages remain
after pairing. [SciPy Wilcoxon documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.wilcoxon.html)

## Recommended simplest approach — not implemented

**Retain all conversations, use page-clustered uncertainty for RQ2 mean
differences, and keep RQ3 AUC/rank-biserial comparisons descriptive.**

For each measure, an ordinary least-squares calculation with an intercept and a
single binary indicator (derailed=1, stable=0) gives exactly the Step 8A difference
between group means. There are no added predictors or NLP models. Each conversation
keeps equal weight. Use `page_id` clusters for the standard error, which measures
uncertainty in that difference while allowing observations on one page to be related.
This is a large-sample inference approach; it does not require each group's scores
to be normally distributed. There are 1,701 page clusters, rather than a small
number of clusters. Cluster-robust methods still rely on appropriate between-cluster
independence and regularity assumptions. [Cameron and Miller, cluster-robust inference](https://cameron.econ.ucdavis.edu/research/Cameron_Miller_JHR_2015_February.pdf)

This is **not** a matched-pair or within-page effect estimate. Clustering changes
the uncertainty, not the mean difference. It does not control for page/topic
confounding, conversation length, or nonrandom cleaning. It answers the limited
question of whether mean volatility differs in the retained groups, not whether
derailment causes volatility or vice versa.

For RQ3, pooled empirical AUC remains a descriptive property of the retained
scores: compare all derailed-stable combinations, giving ties half weight. It is
not restricted to the original matched pairs. Define higher values as pointing
toward derailment. With the same unpaired convention, rank-biserial equals
`2 * AUC - 1`, so the two provide the same ordering rather than independent evidence.
No independent-observation p-values or confidence intervals should be attached
to these values automatically. Reporting the highest observed AUC does not prove
that its measure is statistically superior or that it generalizes. Attack turns
are included, so it does not demonstrate pre-attack prediction.

## Approval required before Step 8B implementation

The following is a concrete proposal, not an approved analysis:

1. RQ2: eight unadjusted mean contrasts, using intercept-plus-label OLS and
   page-clustered standard errors; retain all 3,342 conversations and equal
   conversation weighting. Accept the explicitly stated between-page independence
   assumption and observational limitations.
2. Use a finite-sample cluster correction `G/(G-1) * (N-1)/(N-k)` with G=1,701
   pages, N=3,342 conversations and k=2 coefficients, and two-sided t inference
   with G-1=1,700 degrees of freedom. This corrects the covariance estimate; it
   does not add covariates or change the volatility data. These options are
   supported by [statsmodels](https://www.statsmodels.org/stable/generated/statsmodels.regression.linear_model.RegressionResults.get_robustcov_results.html).
3. Use alpha=0.05 and Holm correction across the eight RQ2 p-values; report raw
   and adjusted p-values. No AUC-versus-AUC tests are included.
4. RQ3: pooled AUC and unpaired rank-biserial point estimates for all eight
   measures, derailed positive, higher volatility pointing toward derailment,
   ties counted as half for AUC, and no data-driven reversal of direction.
   State only which has the highest observed AUC; no confidence intervals,
   significance claim about that ordering, or automatic small/medium/large labels.

If rank-based inference or uncertainty for RQ3 is essential, choose the
page-cluster-bootstrap option instead and agree its settings before implementation.
No option here is authorized merely by being recommended.

## Verification, files and reproduction

Verified unique retained IDs, raw label agreement, reciprocal partner links,
partner existence, opposite labels, pair disjointness, year/page agreement,
and the partition into 2,788 paired plus 554 unmatched conversations.
Input file hashes are unchanged. The review uses Python 3.13.7 and standard-library
metadata counts only; no random sampling or seed is involved.

- `scripts/review_cga_dependence.py`: reproducible metadata checks and counts.
- `.docs/step_8b_dependence_review.json`: detailed counts, input paths and hashes.
- `.docs/step_8b_dependence_review.md`: this review and unimplemented recommendations.
- `.docs/observations.md`: dependence concern recorded.

Reproduce the metadata review with
`.\.venv\Scripts\python.exe scripts/review_cga_dependence.py`.
It writes only the review JSON; it does not run the proposed statistical methods.

## Short plain-language summary

Many conversations are linked, both through matching and through shared pages.
Every complete pair has one stable and one derailed conversation on the same page.
The unmatched conversations lost their partners during the earlier ordering filter.
Keeping all conversations and allowing conversations on the same page to be related
is the simplest recommended route. No statistical method has been implemented;
approval is needed before proceeding.
