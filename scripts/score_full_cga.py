"""Step 6: full CGA scoring using the unchanged Step 5 implementation."""
import csv
import argparse
import hashlib
import json
import math
import os
import platform
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['TRANSFORMERS_OFFLINE'] = '1'
import score_sample as scoring

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/processed/cga_clean.csv'
OUTPUT = ROOT / 'data/processed/cga_scored.csv'
PARTIAL = OUTPUT.with_suffix('.partial.csv')
SCORES = ['negative', 'neutral', 'positive', 'polarity', 'anger_score']


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resume', action='store_true', help='Continue a validated partial output')
    args = parser.parse_args()
    started = datetime.now(timezone.utc).isoformat()
    clock = time.monotonic()
    if OUTPUT.exists() or (PARTIAL.exists() and not args.resume):
        raise SystemExit('Output or partial output already exists; stop to avoid overwriting it.')
    source_hash = digest(SOURCE)
    csv.field_size_limit(10_000_000)
    with SOURCE.open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        original_fields = reader.fieldnames
        rows = list(reader)
    fields = original_fields + SCORES + ['is_empty', 'truncated']
    resumed_rows = 0
    if args.resume:
        with PARTIAL.open(encoding='utf-8', newline='') as f:
            reader = csv.DictReader(f)
            assert reader.fieldnames == fields
            previous = list(reader)
        assert len(previous) <= len(rows)
        for original, saved in zip(rows, previous):
            assert None not in saved and all(v is not None for v in saved.values())
            assert all(saved[k] == original[k] for k in original_fields)
            assert saved['is_empty'] == str(not original['text'].strip())
            assert saved['truncated'] in ('True', 'False')
            if saved['is_empty'] == 'True':
                assert all(saved[k] == '' for k in SCORES)
                assert saved['truncated'] == 'False'
            else:
                assert all(math.isfinite(float(saved[k])) for k in SCORES)
                assert math.isclose(sum(float(saved[k]) for k in SCORES[:3]), 1, abs_tol=1e-6)
                assert math.isclose(float(saved['polarity']), float(saved['positive'])-float(saved['negative']), abs_tol=1e-12)
        resumed_rows = len(previous)
        print(f'Validated {resumed_rows} existing rows; resuming without rescoring them.', flush=True)
    print(f'Step 6: {len(rows)} rows; offline CPU inference, one turn at a time.', flush=True)
    loaded = []
    for name, revision in ((scoring.SENTIMENT_MODEL, scoring.SENTIMENT_REVISION),
                           (scoring.ANGER_MODEL, scoring.ANGER_REVISION)):
        options = dict(revision=revision, cache_dir=scoring.CACHE, local_files_only=True)
        tokenizer = scoring.AutoTokenizer.from_pretrained(name, **options)
        model = scoring.AutoModelForSequenceClassification.from_pretrained(name, **options).to('cpu').eval()
        loaded.append((tokenizer, model))
    (st, sm), (at, am) = loaded
    labels = {int(i): label.lower() for i, label in sm.config.id2label.items()}
    with PARTIAL.open('a' if args.resume else 'x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        if not args.resume:
            writer.writeheader()
        for start in range(resumed_rows, len(rows), 50):
            # Groups only control disk writes and progress. Inference stays one turn at a time.
            result = scoring.score_turns(rows[start:start+50], st, sm, labels, at, am)
            writer.writerows(result)
            f.flush()
            print(f'Saved {min(start+50, len(rows))}/{len(rows)} rows; elapsed {time.monotonic()-clock:.0f}s', flush=True)
    with PARTIAL.open(encoding='utf-8', newline='') as f:
        saved = list(csv.DictReader(f))
    assert len(saved) == len(rows)
    empty = truncated = out_of_range = 0
    for original, row in zip(rows, saved):
        assert all(row[k] == original[k] for k in original_fields)
        is_empty = not original['text'].strip()
        assert row['is_empty'] == str(is_empty)
        expected_truncated = False
        if is_empty:
            empty += 1
            assert all(row[k] == '' for k in SCORES)
        else:
            values = {k: float(row[k]) for k in SCORES}
            assert all(math.isfinite(v) for v in values.values())
            assert all(0 <= values[k] <= 1 for k in SCORES[:3])
            assert math.isclose(sum(values[k] for k in SCORES[:3]), 1, abs_tol=1e-6)
            assert math.isclose(values['polarity'], values['positive']-values['negative'], abs_tol=1e-12)
            out_of_range += not 0 <= values['anger_score'] <= 1
            expected_truncated = any(len(tok(original['text'], truncation=False)['input_ids']) > 512
                                     for tok in (st, at))
        assert row['truncated'] == str(expected_truncated)
        truncated += expected_truncated
    assert digest(SOURCE) == source_hash
    PARTIAL.rename(OUTPUT)
    convs = {r['conversation_id']: r['label'] for r in rows}
    meta = dict(step=6, started_utc=started, completed_utc=datetime.now(timezone.utc).isoformat(),
                elapsed_seconds=time.monotonic()-clock, resumed_rows=resumed_rows,
                input=str(SOURCE.relative_to(ROOT)),
                output=str(OUTPUT.relative_to(ROOT)), input_sha256=source_hash, output_sha256=digest(OUTPUT),
                script_sha256=digest(Path(__file__)), scoring_script_sha256=digest(ROOT/'scripts/score_sample.py'),
                total_turns=len(rows), scored_turns=len(rows)-empty, empty_turns=empty, truncated_turns=truncated,
                conversations=len(convs), conversation_labels=dict(Counter(convs.values())),
                sentiment_model=scoring.SENTIMENT_MODEL, sentiment_revision=scoring.SENTIMENT_REVISION,
                anger_model=scoring.ANGER_MODEL, anger_revision=scoring.ANGER_REVISION,
                sentiment_formula='softmax(logits); polarity=P(positive)-P(negative)',
                anger_formula='raw regression output, no clipping', anger_outside_intended_scale=out_of_range,
                max_sequence_length=512, empty_rule='text.strip() is empty; keep row with blank scores',
                truncation_rule='True if either tokenizer input exceeds 512 tokens; original text preserved',
                inference='CPU, eval mode, torch.inference_mode, one turn at a time, offline',
                sampling='none; all original rows in original order', random_seed='not applicable; no random sampling',
                python=platform.python_version(), torch=scoring.torch.__version__,
                transformers=scoring.transformers.__version__, torch_threads=scoring.torch.get_num_threads(),
                validation=['all rows and original fields preserved in exact order', 'empty scores and flags verified',
                            'finite scores, probability sums and polarity formula verified',
                            'all truncation flags independently checked with both tokenizers', 'input hash unchanged'])
    (ROOT/'.docs/step_6_run.json').write_text(json.dumps(meta, indent=2)+'\n', encoding='utf-8')
    report = f'''# Step 6: Full cleaned CGA scoring

## Results

Scored the full cleaned dataset with the unchanged Step 5 scoring function.
No volatility measures or statistical comparisons were calculated.

- Conversations: {len(convs):,} ({meta['conversation_labels'].get('stable',0):,} stable; {meta['conversation_labels'].get('derailed',0):,} derailed).
- Original and output rows: {len(rows):,}.
- Scored turns: {len(rows)-empty:,}.
- Empty turns retained with missing scores: {empty:,}.
- Truncated model inputs: {truncated:,} turns (either tokenizer).
- Raw anger scores outside the intended 0-1 scale: {out_of_range}; no clipping applied.

## Execution and approved rules

Sentiment: `{scoring.SENTIMENT_MODEL}`, revision `{scoring.SENTIMENT_REVISION}`.
Anger: `{scoring.ANGER_MODEL}`, revision `{scoring.ANGER_REVISION}`.

Sentiment probabilities use softmax; polarity is P(positive) minus P(negative).
Anger is the raw regression output. Empty/whitespace-only turns have blank score
fields and `is_empty=True`. Inputs longer than 512 tokens are truncated for the
models only and flagged `truncated=True`. No other text preprocessing is applied.
All comments, including attack comments, are retained; scoring does not decide
which turns a later volatility analysis should use.

Python {meta['python']}, PyTorch {meta['torch']}, Transformers {meta['transformers']}.
CPU inference, evaluation mode, gradients disabled, offline cached models.
Inference remains one turn at a time; results are written every 50 rows.
No sampling or random seed is needed. This execution took {meta['elapsed_seconds']/60:.1f} minutes,
including loading and verification. It resumed {resumed_rows:,} previously saved rows
after validating their original fields and scores. The earlier process stopped before
completion; its saved rows were retained. Runtime here excludes that earlier process.
UTC timestamps and hashes are in the run metadata.

## Verification and limitations

All original rows and fields, including full text and turn ordering, were compared
against the saved output. Empty flags, missing scores, finite outputs, sentiment
probability sums, polarity formulas, and truncation flags passed checks.
The source file SHA-256 hash is unchanged. No conversations were filtered out.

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

Run from the project root: `.\\.venv\\Scripts\\python.exe scripts/score_full_cga.py`.
The script stops if the final or partial output already exists, to avoid overwriting it.
Use `--resume` to continue an existing partial output after prefix validation.
During execution, unfinished results use `cga_scored.partial.csv`; the final name is
assigned only after validation succeeds.

## Short summary

All {len(rows):,} original comments were retained. The models scored {len(rows)-empty:,}
non-empty comments; {empty:,} empty comments have no scores. The cleaned source is
unchanged. The scored dataset is saved separately. No volatility or comparisons
have been calculated in Step 6.
'''
    (ROOT/'.docs/step_6_full_scoring.md').write_text(report, encoding='utf-8')
    print(json.dumps(meta), flush=True)
    print('Step 6 complete: output validated and report saved.', flush=True)


if __name__ == '__main__':
    main()
