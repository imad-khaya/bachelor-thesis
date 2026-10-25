# Step 7: Full CGA emotional volatility

## Results and scope

Calculated eight values for each of **3,342 conversations**: four measures
for sentiment polarity and the same four for anger intensity. Saved one row per
conversation in `data/processed/cga_volatility.csv`.

- Input: 20,850 turns from the verified Step 6 output.
- Scored turns used: 20,677.
- Empty/unscored turns omitted from trajectories: 173; source rows retained unchanged.
- Truncated-input scores retained: 332.
- Conversations excluded: 0. All have at least 2 scored turns.
- Consecutive scored pairs bridging empty-turn gaps: 134.
- Calculated and independently verified values: **26,736**.

No models were rerun. No stable-versus-derailed comparisons, group summaries,
statistical tests, or additional volatility measures were calculated.

## Approved methodology

The user's Step 7 approval applies the prototype formulas to the full dataset.
All turns, including personal-attack turns, are included when scored. Existing
turn order is validated and preserved without sorting. Empty/unscored turns are
skipped, connecting consecutive scored turns. There is no interpolation, clipping,
time weighting, speaker separation, or extra conversation-length adjustment.
The script stops before calculation if any conversation has fewer than two scored turns.

For an ordered scored trajectory x_1,...,x_n with mean mu:

| Measure | Formula |
| --- | --- |
| Population standard deviation | sqrt(sum((x_i - mu)^2) / n) |
| Range | max(x) - min(x) |
| Mean absolute consecutive change | sum(abs(x_i - x_(i-1)), i=2,...,n) / (n - 1) |
| Maximum absolute consecutive change | max(abs(x_i - x_(i-1)), i=2,...,n) |

Sentiment uses Step 6 `polarity`; anger uses Step 6 `anger_score`.
Model revisions and score-generation details remain recorded in `step_6_run.json`.
No rounding is applied before saving the volatility values.

## Verification and execution

Python 3.13.7; Python `statistics.pstdev` for population SD.
Independent NumPy 2.5.3 verification used `std(ddof=0)`, `ptp`, and
absolute consecutive differences. All 26,736 saved values matched with
relative and absolute tolerances of 1e-12. Known-answer checks covered changing,
constant and two-turn trajectories, plus the fewer-than-two stop guard.

Verified conversation IDs, labels, counts, and output conversation order.
The input matches the Step 6 checksum and is unchanged after this run.
Execution is deterministic; no random sampling or random seed is involved.

## Limitations

These measures describe changes in model scores, not verified human emotions.
Sarcasm errors and anger-score calibration limits carry over from scoring.
The 332 truncated-input scores cover only the beginnings of those comments.
Bridging empty turns means some consecutive scored pairs are not adjacent original comments.
Conversation length can affect range and maximum shift. Sentiment and anger use
different scales. Absolute changes measure size, not whether emotion rises or falls.
Changes can be between different speakers. Including attack turns does not establish
that these measures predict attacks before they occur. No group-level conclusions
are made in this step.

## Files and reproduction

- `scripts/calculate_cga_volatility.py`: calculation, input checks and independent verification.
- `data/processed/cga_volatility.csv`: IDs, labels, four turn-count fields, and eight volatility columns.
- `.docs/step_7_run.json`: formulas, approved rules, versions, hashes, counts and verification results.
- `.docs/step_7_volatility.md`: this report.

Reproduce from the project root:
`.\.venv\Scripts\python.exe scripts/calculate_cga_volatility.py`.
The script refuses to overwrite an existing result file.

## Short plain-language summary

Each conversation now has four measurements of sentiment variation and four of
anger variation. All 3,342 conversations were retained, and all 26,736
numbers passed independent checks. The scored comments were not changed.
Comparing stable and derailed conversations is left for a later requested step.
