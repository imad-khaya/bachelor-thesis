# Step 9: Interpretation of the completed thesis analysis

## Scope and evidence

This report answers the three questions in the [thesis proposal](bachelor_thesis-1.pdf), Section 1.4, using the approved methods and completed Steps 1–8B. It interprets existing results only. No new analyses, tests, data changes or methodological decisions were made.

The analysis covers **3,342 retained CGA conversations: 1,665 stable and 1,677 derailed**. Stable means no annotated personal attack; derailed means an annotated attack is present. These labels do not directly describe emotional calmness. Of 20,850 comments, 20,677 received model scores. All retained conversations entered the volatility and statistical comparisons.

## RQ1: How can emotional volatility in online conversations be defined using time-series-based variability measures?

**Answer:** Operationally, emotional volatility is variation in an ordered sequence of model-derived emotion scores. Each conversation has a sentiment polarity trajectory and an anger intensity trajectory. Four measures describe each trajectory, giving eight values per conversation.

Sentiment uses `P(positive) - P(negative)` from the approved Cardiff model. Anger uses the approved Garrett Baber model's raw regression output. The pinned models and revisions are recorded in [Step 6](step_6_full_scoring.md). These are estimates of expressed emotion, not direct measurements of participants' feelings.

For scored turns `x_1,...,x_n`, with mean `mu`:

| Measure | Approved formula | What it describes |
| --- | --- | --- |
| Population standard deviation | `sqrt(sum((x_i - mu)^2) / n)` | Overall spread around the conversation mean |
| Range | `max(x) - min(x)` | Distance between the lowest and highest scores |
| Mean absolute consecutive change | `sum(abs(x_i - x_(i-1))) / (n-1)` | Average size of a change between consecutive scored turns |
| Maximum absolute consecutive change | `max(abs(x_i - x_(i-1)))` | Largest single change between consecutive scored turns |

SD and range describe global variation: rearranging the same scores does not change them. The two consecutive-change measures depend on turn order. None identifies the direction of change. High volatility therefore does not, by itself, demonstrate rising anger or gradual escalation. A consistently negative or angry conversation can have low volatility.

All scored turns, including attacks, were included. Empty turns were skipped, connecting the surrounding scored turns. Time means turn order here, not elapsed clock time; speakers were not separated. [Step 7](step_7_volatility.md) independently verified all 26,736 values. This verifies calculation accuracy, not the validity of the emotion estimates.

## RQ2: Do stable and derailed conversations exhibit different patterns of emotional volatility?

**Supported finding:** Derailed conversations have higher means and medians on all eight measures. All eight mean differences remain statistically significant after Holm correction at alpha=0.05. This supports differences in average measured volatility under the approved assumptions.

The tests used equal conversation weights and intercept-plus-label OLS. Standard errors were clustered by 1,701 Wikipedia pages, with correction `G/(G-1) * (N-1)/(N-k)` and two-sided t inference with 1,700 degrees of freedom. No covariates were added. The table reproduces rounded [Step 8B results](step_8b_statistical_evaluation.md); differences are derailed minus stable.

| Signal | Measure | Mean difference | Holm-adjusted p | Observed AUC |
| --- | --- | ---: | ---: | ---: |
| Sentiment | Population SD | +0.024925 | 1.0915e-07 | 0.560357 |
| Sentiment | Range | +0.076272 | 1.0274e-08 | 0.561475 |
| Sentiment | Mean absolute change | +0.013663 | 0.045502 | 0.523180 |
| Sentiment | Maximum shift | +0.052403 | 1.1673e-05 | 0.544899 |
| Anger | Population SD | +0.027381 | 1.6238e-165 | 0.785526 |
| Anger | Range | +0.085464 | 8.0797e-184 | 0.793785 |
| Anger | Mean absolute change | +0.023824 | 6.7282e-83 | 0.702847 |
| Anger | Maximum shift | +0.062910 | 8.1417e-134 | 0.755599 |

The groups still overlap: their middle 50% intervals overlap for every measure in [Step 8A](step_8a_descriptive_comparison.md). Higher group averages do not mean that every derailed conversation is more volatile than every stable one. The tests concern means, not every possible distributional or temporal pattern. Statistical significance also does not establish practical usefulness or causation.

## RQ3: Which volatility measure best distinguishes between stable and derailed discussions?

**Supported, limited answer:** Anger range has the **highest observed pooled ROC AUC: 0.793785**, with unpaired rank-biserial correlation **0.587570**. Its group means are 0.1321 for stable conversations and 0.2176 for derailed conversations.

AUC compares every derailed conversation with every stable conversation, using higher volatility to indicate derailment and giving ties half credit. For anger range, the observed ranking success is about 79.38% under this rule. This is not classification accuracy. Rank-biserial equals `2*AUC - 1`, so it expresses the same separation rather than providing independent evidence.

No uncertainty intervals or tests comparing AUCs were calculated. Anger range is therefore the highest observed measure in this dataset, **not an established statistically superior measure**. These results do not demonstrate out-of-sample performance or prediction before an attack.

## Sentiment versus anger: findings and possible interpretations

**Supported findings:** Sentiment describes positive–negative polarity; anger describes one specific emotion. All four anger measures have higher observed AUCs than all four sentiment measures. Sentiment mean absolute change illustrates why significance and discrimination differ: its adjusted p is 0.0455, but its AUC is only 0.5232, near the 0.5 reference for no ranking advantage.

Raw volatility values use different scales and should not be compared as equivalent amounts of emotion. Anger scores are not probabilities. Higher average volatility also differs from greater spread across conversations: Step 8A found lower group SDs for derailed conversations on the sentiment measures, but higher group SDs on the anger measures.

**Possible interpretations, not established explanations:** Anger variation may relate more directly to personal attacks than broad sentiment variation. Negative sentiment may also occur during civil disagreement. Attack inclusion or model behavior could contribute to the observed separation. The analysis does not distinguish these explanations. Anger range's result alone cannot reveal whether changes were gradual, sudden or repeated, because range ignores order.

## Main limitations

- **Attack-turn inclusion:** Scores include the attack itself. Differences may partly reflect language at derailment rather than an earlier warning. Temporal precedence and causal direction were not established.
- **Model errors:** Tweet-trained models may transfer imperfectly to Wikipedia discussions. Step 5 documented sarcastic text scored as strongly positive. Anger has a nonzero baseline and unverified calibration. Functionality checks did not validate emotion accuracy on CGA.
- **Incomplete score trajectories:** There are 173 unscored empty turns and 134 changes spanning empty-turn gaps. Scores for 332 truncated inputs represent only the first 512 input tokens. These choices can affect measured variation.
- **Conversation length:** Longer trajectories offer more opportunities for extreme scores or large shifts. No length adjustment was applied, so differences cannot be attributed solely to emotional dynamics. Changes can also occur between different speakers.
- **Matched conversations and page dependence:** There are 1,394 complete stable–derailed pairs and 554 unmatched retained conversations. All complete pairs share a page; 97 pages contain multiple pairs. Page clustering allows within-page dependence, but assumes independence between pages. Cross-page speaker links were not assessed. It changes uncertainty, not the mean contrast, and does not control for page topics. The analysis is neither a matched-pair comparison nor a within-page effect estimate.
- **Filtering and scope:** The ordering filter retained 3,342 of 4,188 conversations and excluded 846 with questionable ordering. All 554 unmatched partners were lost through that earlier filter. Random exclusion is not established. Findings concern the retained English Wikipedia corpus, not all online discussions or other languages.

## Sources and files

Reviewed the proposal and completed reports for [Step 1](step_1_cga_inspection.md), [2A](step_2a_ordering_quality.md), [2B](step_2b_clean_cga.md), [3A](sentiment_model_comparison.md), [3B](step_3b_sentiment_test.md), [4](step_4_anger_model_test.md), [5](step_5_sample_scoring.md), the [prototype](preliminary_results.md), and Steps 6–8B linked above. Pair and page details come from the [dependence review](step_8b_dependence_review.md). Numerical claims were checked against the saved Step 8B CSVs; no calculations were rerun.

Created `.docs/step_9_interpretation.md` and added an interpretation note to `.docs/observations.md`. Existing datasets, scripts and result files were preserved.

## Short plain-language summary

We defined volatility as variation in sentiment and anger scores across a conversation. Derailed conversations had higher average volatility on all eight measures, with significant mean differences under the approved tests. Anger measures showed greater observed separation than sentiment measures. Anger range had the highest AUC. This does not prove it is better than the other measures or that it can predict future attacks. The findings describe model scores in the retained conversations, including their attack turns.
