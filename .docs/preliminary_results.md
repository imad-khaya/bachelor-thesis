# Preliminary/prototype results: 100 CGA conversations

## Status and scope

Completed the preliminary experiment on 50 stable and 50 derailed conversations. These are prototype results only. The main thesis methodology, datasets, pipeline, and completed steps were not changed. No statistical tests, additional volatility metrics, or new models were used.

## Sample and scoring

Sampling follows Step 5: `random.Random(42).sample()` on sorted conversation IDs, sampling 50 stable first and then 50 derailed using the same random generator. No conversation was excluded or replaced after sampling. Turns follow the existing `turn_number` order.

| Label | Conversations | Total turns | Scored | Empty | Truncated inputs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stable | 50 | 314 | 312 | 2 | 1 |
| Derailed | 50 | 321 | 317 | 4 | 6 |

**635 turns total: 629 scored, 6 empty, 7 truncated.** Every conversation has at least 3 scored turns, so the fewer-than-two stop condition did not occur.

- Sentiment: `cardiffnlp/twitter-roberta-base-sentiment-latest`, revision `3216a57f2a0d9c45a2e6c20157c20c49fb4bf9c7`.
- Anger: `garrettbaber/twitter-roberta-base-anger-intensity`, revision `1c4db45f14c3eac8b04c2eda03bec9579d32982b`.
- Reused `scripts/score_sample.py::score_turns` unchanged. Sentiment polarity is P(positive) - P(negative); anger is the raw regression output, without clipping or calibration.
- Empty/whitespace-only turns remain in the scored CSV with blank scores. No other text preprocessing was applied. Inputs above 512 tokens were truncated for inference; full original text remains in the CSV.
- CPU inference, evaluation mode, gradients disabled, cached models loaded with `local_files_only=True`.
- Python 3.13.7, PyTorch 2.14.0+cpu, Transformers 5.17.0, NumPy 2.5.3, Matplotlib 3.11.2. Plotting dependencies were installed in a separate prototype cache folder.

## Approved prototype formulas

The user explicitly approved these decisions for this prototype only. For each conversation and each signal, let x_1,...,x_n be its scored turns after omitting empty turns, and let mu be their mean. Attack turns are included.

| Measure | Formula |
| --- | --- |
| Population standard deviation | sqrt(sum((x_i - mu)^2, i=1,...,n) / n) |
| Range | max(x) - min(x) |
| Mean absolute turn-to-turn change | sum(abs(x_i - x_(i-1)), i=2,...,n) / (n - 1) |
| Maximum shift | max(abs(x_i - x_(i-1)), i=2,...,n) |

Consecutive scored turns bridge gaps from empty turns; 5 such gaps occurred. No interpolation, time weighting, or length normalization was applied. A conversation with fewer than two scored turns stops the experiment rather than being dropped, replaced, or assigned a value.

## Descriptive comparison

Each conversation contributes one value per measure and signal, with equal weight within its label. Means and medians below are rounded to four decimals; CSV files retain full precision. These summaries follow the descriptive comparison in thesis Sections 1.8-1.9 (PDF page 7).

### Sentiment volatility

| Measure | Stable mean | Derailed mean | Stable median | Derailed median |
| --- | ---: | ---: | ---: | ---: |
| Population SD | 0.3023 | 0.3365 | 0.2782 | 0.3137 |
| Range | 0.8549 | 0.9532 | 0.7889 | 0.9351 |
| Mean absolute change | 0.3686 | 0.4284 | 0.3521 | 0.3956 |
| Maximum shift | 0.7100 | 0.7849 | 0.7157 | 0.7351 |

![PRELIMINARY sentiment comparison](../reports/preliminary_prototype/preliminary_sentiment.png)

### Anger volatility

| Measure | Stable mean | Derailed mean | Stable median | Derailed median |
| --- | ---: | ---: | ---: | ---: |
| Population SD | 0.0477 | 0.0779 | 0.0464 | 0.0736 |
| Range | 0.1373 | 0.2280 | 0.1385 | 0.2210 |
| Mean absolute change | 0.0570 | 0.0897 | 0.0571 | 0.0803 |
| Maximum shift | 0.1064 | 0.1718 | 0.1090 | 0.1522 |

![PRELIMINARY anger comparison](../reports/preliminary_prototype/preliminary_anger.png)

Each plot shows the four approved measures, with one dot per conversation. Solid lines indicate group means; dashed lines indicate medians. Horizontal offsets only separate dots visually. Vertical scales differ across measures and signals.

## Findings and limitations

- Derailed conversations have higher means and medians for all four measures in both signals in this sample. The plots show overlapping distributions in both groups; this is not evidence of a clean separation or statistical significance.
- Because attack turns are included, the comparison describes full conversations including the derailment event. It does not demonstrate prediction before an attack. The main thesis decision on attack-turn inclusion remains open.
- This is a single balanced random sample of 100 conversations. No statistical tests, classifier, significance claims, or ranking of a best measure were added.
- Conversation lengths vary (3-11 scored turns for stable, 3-10 for derailed). No length matching or adjustment was requested or applied; range and maximum shift may depend on the number of observed turns.
- Empty-turn omission creates 5 changes spanning an unscored turn. These are consecutive scored observations, not always adjacent original turns.
- Seven truncated inputs, including the previously observed 140,256-character turn, were scored only from their first 512 tokens. Sarcasm errors and the anger model's nonzero baseline remain limitations documented in Step 5; neither was corrected. Anger outputs in this sample range from 0.2327 to 0.7977.
- Sentiment and anger use different score scales; their raw volatility magnitudes should not be compared as if they used a common scale.

## Verification

- Independently reproduced the selected IDs and confirmed 50 conversations per label.
- Verified all original fields and row membership against `cga_clean.csv`, including full text, empty rows, and attack annotations.
- Independently recomputed all 800 conversation-level volatility values with NumPy and all group means and medians from saved CSVs; all matched.
- Checked formulas against a known trajectory and a constant trajectory, and checked the short-trajectory stop guard.
- SHA-256 checks confirmed all 31 protected files were unchanged: data files, pre-existing scripts, completed-step artifacts, and the thesis PDF. Both plots were visually inspected.
- PowerShell marked model/font-cache stderr messages as native-command errors in the captured console log. The Python run reached its completion message and wrote its metadata; independent output checks passed.

## Files and reproduction

All numerical results, figures, metadata, and plotting requirements are under `reports/preliminary_prototype/`:

- `preliminary_sample.csv`: selected IDs, labels, and turn counts (100 rows).
- `preliminary_turns_scored.csv`: preserved original columns plus Step 5 scores and flags (635 rows).
- `preliminary_conversation_volatility.csv`: four measures per signal and conversation (100 rows).
- `preliminary_descriptive_statistics.csv`: means and medians by label, signal, and measure (16 rows).
- `preliminary_sentiment.png`, `preliminary_anger.png`: two comparison figures with four panels each.
- `preliminary_run.json`: sampling, revisions, versions, formulas, IDs, counts, and before/after hashes.
- `preliminary_validation.json`: independent verification results.
- `preliminary_execution.log`: captured execution output.
- `requirements-plotting.txt`: pinned dependencies for the separate plotting folder.

The standalone runner is `scripts/preliminary_experiment.py`. It imports the existing Step 5 scoring function without modifying that module. This report and `.docs/observations.md` document the findings.

Reproduce from the project root using the existing thesis environment and cached models:

```powershell
.\.venv\Scripts\python.exe -m pip install --target .cache/preliminary_plot_dependencies --no-deps -r reports/preliminary_prototype/requirements-plotting.txt
.\.venv\Scripts\python.exe scripts/preliminary_experiment.py
```

The dependency installation is needed only when the prototype plotting folder is absent. Re-running overwrites the prototype runner's outputs only. The narrative report, observations, and independent validation record document this completed run.

## Short plain-language summary

The prototype scored 100 conversations and calculated the four approved volatility measures for sentiment and anger. Derailed conversations had higher average and median volatility on every measure, although the groups overlap. These are preliminary descriptive results with attack turns included, not evidence of predictive performance or statistical significance. The main datasets and thesis pipeline were left unchanged.
