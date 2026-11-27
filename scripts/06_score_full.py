"""Step 6: Score all CGA turns with sentiment and anger models.

Reuses the Step 5 score_turns() function. Writes results in batches of 50
with --resume support for interrupted runs.
"""

import argparse
import csv
import importlib
import math
import os
import time
from collections import Counter
from pathlib import Path

os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['TRANSFORMERS_OFFLINE'] = '1'
scoring = importlib.import_module('05_score_sample')

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/processed/cga_clean.csv'
OUTPUT = ROOT / 'data/processed/cga_scored.csv'
PARTIAL = OUTPUT.with_suffix('.partial.csv')
SCORES = ['negative', 'neutral', 'positive', 'polarity', 'anger_score']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resume', action='store_true')
    args = parser.parse_args()

    if OUTPUT.exists() or (PARTIAL.exists() and not args.resume):
        raise SystemExit('Output or partial output already exists.')

    csv.field_size_limit(10_000_000)
    clock = time.monotonic()

    with SOURCE.open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        original_fields = reader.fieldnames
        rows = list(reader)
    fields = original_fields + SCORES + ['is_empty', 'truncated']

    # Resume validation
    resumed_rows = 0
    if args.resume and PARTIAL.exists():
        with PARTIAL.open(encoding='utf-8', newline='') as f:
            previous = list(csv.DictReader(f))
        for orig, saved in zip(rows, previous):
            assert all(saved[k] == orig[k] for k in original_fields)
        resumed_rows = len(previous)
        print(f'Validated {resumed_rows} rows; resuming.', flush=True)

    print(f'Step 6: {len(rows)} rows, offline CPU inference.', flush=True)

    # Load models
    loaded = []
    for name, revision in ((scoring.SENTIMENT_MODEL, scoring.SENTIMENT_REVISION),
                           (scoring.ANGER_MODEL, scoring.ANGER_REVISION)):
        options = dict(revision=revision, cache_dir=scoring.CACHE, local_files_only=True)
        tokenizer = scoring.AutoTokenizer.from_pretrained(name, **options)
        model = scoring.AutoModelForSequenceClassification.from_pretrained(
            name, **options).to('cpu').eval()
        loaded.append((tokenizer, model))
    (st, sm), (at, am) = loaded
    labels = {int(i): label.lower() for i, label in sm.config.id2label.items()}

    # Score in batches
    with PARTIAL.open('a' if args.resume else 'x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        if not args.resume:
            writer.writeheader()
        for start in range(resumed_rows, len(rows), 50):
            result = scoring.score_turns(rows[start:start + 50], st, sm, labels, at, am)
            writer.writerows(result)
            f.flush()
            done = min(start + 50, len(rows))
            print(f'  {done}/{len(rows)} rows | {time.monotonic() - clock:.0f}s', flush=True)

    # Validate output
    with PARTIAL.open(encoding='utf-8', newline='') as f:
        saved = list(csv.DictReader(f))
    assert len(saved) == len(rows)

    empty = 0
    for orig, row in zip(rows, saved):
        assert all(row[k] == orig[k] for k in original_fields)
        if not orig['text'].strip():
            empty += 1
            assert all(row[k] == '' for k in SCORES)
        else:
            # Sanity: probabilities sum to 1, polarity = P(pos) - P(neg)
            probs = [float(row[k]) for k in SCORES[:3]]
            assert math.isclose(sum(probs), 1, abs_tol=1e-6)
            assert math.isclose(float(row['polarity']),
                                float(row['positive']) - float(row['negative']),
                                abs_tol=1e-12)

    PARTIAL.rename(OUTPUT)
    convs = Counter(r['label'] for r in rows)
    print(f'Step 6 complete: {len(rows)} rows ({len(rows) - empty} scored, {empty} empty).')
    print(f'  Conversations: {sum(convs.values())} ({convs["stable"]} stable, {convs["derailed"]} derailed)')
    print(f'  Output: {OUTPUT}')


if __name__ == '__main__':
    main()
