# Step 8A: Descriptive comparison of CGA emotional volatility

## Scope and approved conventions

Compared all 3,342 conversations: 1,665 stable and 1,677 derailed. No conversations were excluded. Each conversation has equal weight within its group. Existing turn scores and volatility values were not changed.

The user approved population SD (divide by N) for the group summaries, inclusive quartiles, and ECDF plots. Group SD describes the spread across conversations. It is separate from the within-conversation SD used as one volatility measure.

Quartiles use `statistics.quantiles(n=4, method="inclusive")`: linear interpolation at index (N - 1) * p in the sorted values, with p = 0.25, 0.50, 0.75. Q2 equals the median. Raw differences are derailed minus stable, in original score units. They are not standardized effect sizes.

All attack turns, missing-score handling, and Step 7 formulas remain as approved. No statistical tests were performed or selected; no effect sizes were calculated and no measures were ranked.

## Group summaries

Numbers below are rounded to four decimals. CSV outputs retain full precision.

### Sentiment

| Measure | Group | Mean | Median / Q2 | Group population SD | Q1 | Q3 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Population SD | stable | 0.3137 | 0.2991 | 0.1361 | 0.2234 | 0.3961 |
| Population SD | derailed | 0.3386 | 0.3236 | 0.1295 | 0.2560 | 0.4038 |
| Range | stable | 0.8890 | 0.8406 | 0.3905 | 0.6137 | 1.1490 |
| Range | derailed | 0.9653 | 0.9189 | 0.3759 | 0.7295 | 1.1674 |
| Mean absolute consecutive change | stable | 0.4074 | 0.3792 | 0.2023 | 0.2652 | 0.5171 |
| Mean absolute consecutive change | derailed | 0.4211 | 0.3897 | 0.1936 | 0.2870 | 0.5273 |
| Maximum absolute consecutive change | stable | 0.7525 | 0.7209 | 0.3526 | 0.4935 | 0.9498 |
| Maximum absolute consecutive change | derailed | 0.8049 | 0.7702 | 0.3442 | 0.5698 | 0.9813 |

### Anger

| Measure | Group | Mean | Median / Q2 | Group population SD | Q1 | Q3 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Population SD | stable | 0.0462 | 0.0433 | 0.0205 | 0.0315 | 0.0578 |
| Population SD | derailed | 0.0736 | 0.0705 | 0.0295 | 0.0531 | 0.0898 |
| Range | stable | 0.1321 | 0.1249 | 0.0599 | 0.0874 | 0.1710 |
| Range | derailed | 0.2176 | 0.2078 | 0.0872 | 0.1562 | 0.2695 |
| Mean absolute consecutive change | stable | 0.0596 | 0.0548 | 0.0300 | 0.0393 | 0.0742 |
| Mean absolute consecutive change | derailed | 0.0834 | 0.0769 | 0.0384 | 0.0567 | 0.1020 |
| Maximum absolute consecutive change | stable | 0.1090 | 0.1016 | 0.0526 | 0.0714 | 0.1385 |
| Maximum absolute consecutive change | derailed | 0.1719 | 0.1596 | 0.0785 | 0.1184 | 0.2091 |

## Direction and size of descriptive differences

Positive differences mean a higher group mean or median in derailed conversations; negative differences mean a lower value.

| Signal | Measure | Mean difference | Median difference |
| --- | --- | ---: | ---: |
| sentiment | Population SD | +0.0249 | +0.0245 |
| sentiment | Range | +0.0763 | +0.0783 |
| sentiment | Mean absolute consecutive change | +0.0137 | +0.0105 |
| sentiment | Maximum absolute consecutive change | +0.0524 | +0.0493 |
| anger | Population SD | +0.0274 | +0.0273 |
| anger | Range | +0.0855 | +0.0829 |
| anger | Mean absolute consecutive change | +0.0238 | +0.0222 |
| anger | Maximum absolute consecutive change | +0.0629 | +0.0580 |

Derailed conversations have higher means in 8 of 8 measurements and higher medians in 8 of 8. These are observed differences in this dataset, not significance or predictive-performance claims.

The middle 50% intervals (Q1 to Q3) overlap between groups for every measurement. Group SD is lower for derailed conversations in all four sentiment measurements, but higher in all four anger measurements. Thus, higher average volatility does not always mean a wider spread across conversations.

## Distribution plots

An ECDF gives the fraction of conversations whose value is at or below the horizontal-axis value. For example, y = 0.75 means 75% of that group is at or below x. A curve farther right at a given fraction indicates higher values at that fraction. These step plots retain every observation, including extreme values; there is no binning or smoothing. Axes are shared between groups within each panel, but differ across measures and signals.

![Sentiment ECDFs](../reports/step_8a/sentiment_ecdf.png)

![Anger ECDFs](../reports/step_8a/anger_ecdf.png)

## Verification and execution

Python 3.13.7, NumPy 2.5.3, Matplotlib 3.11.2. Reused the locally installed plotting dependencies from the prototype. No new dependencies or models were added. No random sampling or random seed is involved.

Verified group membership and unique conversation IDs, the input checksum against Step 7, all 96 saved summary entries (including Q2), all 16 raw differences, and all 16 ECDF curves. Summary checks used independent NumPy calculations with 1e-12 tolerance. ECDF counts were checked at every unique observed value. All existing files under `data/` have unchanged hashes.

Both figures were visually reviewed; fixed margins were used to keep titles, axis labels, and legends visible. The initial sandbox launch could not access the existing plotting library; execution succeeded with access to those installed dependencies. No new package installation was needed.

## Limitations

Attack turns are included, so this does not establish advance prediction of attacks. Model errors, sarcasm, anger calibration, 332 truncated inputs, and 134 gaps bridged over empty turns carry over from earlier steps. Conversation length can affect volatility; no length adjustment was applied. Absolute changes measure size, not direction. Sentiment and anger use different scales, so raw differences should not be used to rank measures across scales. These summaries do not establish statistical significance, causation, or a best measure.

## Files and reproduction

- `scripts/describe_cga_volatility.py`: reproducible summaries, plots, verification and report.
- `reports/step_8a/group_summaries.csv`: 16 group/measure rows, including N, mean, median, population SD, Q1, Q2 and Q3.
- `reports/step_8a/descriptive_differences.csv`: eight mean and median comparisons.
- `reports/step_8a/sentiment_ecdf.png` and `anger_ecdf.png`: four panels each.
- `reports/step_8a/run.json`: conventions, versions, counts, file hashes and verification.
- `.docs/step_8a_descriptive_comparison.md`: this report.
- `.docs/observations.md`: full-dataset descriptive findings and their limits.

Run `.\.venv\Scripts\python.exe scripts/describe_cga_volatility.py` from the project root. The script refuses to overwrite an existing Step 8A output folder. Plotting uses `.cache/preliminary_plot_dependencies`; its version pins are recorded in `reports/preliminary_prototype/requirements-plotting.txt`.

## Short plain-language summary

All 3,342 conversations were compared using the eight existing measurements. Derailed conversations had higher averages in 8 of eight measurements and higher middle values in 8 of eight. The tables show the sizes of these differences, and the plots show the full distributions. The original data are unchanged. Statistical testing and choosing a best measure remain outside this step.
