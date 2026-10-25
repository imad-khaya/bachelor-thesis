# Step 6: Full cleaned CGA scoring

## Results

Scored the full cleaned dataset with the unchanged Step 5 scoring function.
No volatility measures or statistical comparisons were calculated.

- Conversations: 3,342 (1,665 stable; 1,677 derailed).
- Original and output rows: 20,850.
- Scored turns: 20,677.
- Empty turns retained with missing scores: 173.
- Truncated model inputs: 332 turns (either tokenizer).
- Raw anger scores outside the intended 0-1 scale: 0; no clipping applied.

## Execution and approved rules

Sentiment: `cardiffnlp/twitter-roberta-base-sentiment-latest`, revision `3216a57f2a0d9c45a2e6c20157c20c49fb4bf9c7`.
Anger: `garrettbaber/twitter-roberta-base-anger-intensity`, revision `1c4db45f14c3eac8b04c2eda03bec9579d32982b`.

Sentiment probabilities use softmax; polarity is P(positive) minus P(negative).
Anger is the raw regression output. Empty/whitespace-only turns have blank score
fields and `is_empty=True`. Inputs longer than 512 tokens are truncated for the
models only and flagged `truncated=True`. No other text preprocessing is applied.
All comments, including attack comments, are retained; scoring does not decide
which turns a later volatility analysis should use.

Python 3.13.7, PyTorch 2.14.0+cpu, Transformers 5.17.0.
CPU inference, evaluation mode, gradients disabled, offline cached models.
Inference remains one turn at a time; results are written every 50 rows.
No sampling or random seed is needed. This execution took 115.4 minutes,
including loading and verification. It resumed 4,900 previously saved rows
after validating their original fields and scores. The earlier process stopped before
completion; its saved rows were retained. Runtime here excludes that earlier process.
UTC timestamps and hashes are in the run metadata.

## Verification and limitations

All original rows and fields, including full text and turn ordering, were compared
against the saved output. Empty flags, missing scores, finite outputs, sentiment
probability sums, polarity formulas, and truncation flags passed checks.
The source file SHA-256 hash is unchanged. No conversations were filtered out.

A separate final read-back check confirmed the original fields, row order,
counts, score validity, and recorded file hashes. All 31 previously protected
files from the preliminary experiment still match their recorded hashes.
The tokenizer's overlength warning comes from checking the full input length;
the scorer truncates that input before inference. The run completed successfully.

Model scores are estimates, not human emotion annotations. Sarcasm can be
misclassified. Anger is not a probability and has a nonzero baseline. Long turns
are represented only by their first 512 input tokens. Empty turns remain unscored.
These limitations were not corrected by introducing new preprocessing or models.

## Files and reproduction

- `scripts/score_full_cga.py`: Step 6 runner; imports the unchanged Step 5 scorer.
- `data/processed/cga_scored.csv`: original eight columns plus five scores and two flags.
- `.docs/step_6_run.json`: versions, revisions, counts, execution details and hashes.
- `.docs/step_6_full_scoring.md`: this report.
- `reports/step_6_execution.log`: execution log from this run.
- `reports/step_6_resume.log` and `reports/step_6_resume_errors.log`: resumed execution logs.
- `.docs/observations.md`: updated with full-dataset scoring coverage limitations.

Run from the project root: `.\.venv\Scripts\python.exe scripts/score_full_cga.py`.
The script stops if the final or partial output already exists, to avoid overwriting it.
Use `--resume` to continue an existing partial output after prefix validation.
During execution, unfinished results use `cga_scored.partial.csv`; the final name is
assigned only after validation succeeds.

## Short summary

All 20,850 original comments were retained. The models scored 20,677
non-empty comments; 173 empty comments have no scores. The cleaned source is
unchanged. The scored dataset is saved separately. No volatility or comparisons
have been calculated in Step 6.
