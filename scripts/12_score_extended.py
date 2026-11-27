"""Step 12: Score CGA turns with toxicity and Hartmann emotion models.

Reads cga_scored.csv (sentiment + anger from Step 6), adds toxicity and
7 Hartmann emotion scores, saves to cga_extended_scores.csv.

Models:
  - unitary/unbiased-toxic-roberta: toxicity (sigmoid, multi-label)
  - j-hartmann/emotion-english-distilroberta-base: 7 Ekman emotions (softmax)
"""

import argparse
import csv
import math
import os
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('HF_HOME', str(ROOT / '.cache' / 'huggingface'))
os.environ.setdefault('HF_HUB_DISABLE_SYMLINKS_WARNING', '1')

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

SOURCE = ROOT / 'data' / 'processed' / 'cga_scored.csv'
OUTPUT = ROOT / 'data' / 'processed' / 'cga_extended_scores.csv'
PARTIAL = OUTPUT.with_suffix('.partial.csv')

TOXICITY_MODEL = 'unitary/unbiased-toxic-roberta'
TOXICITY_REVISION = '36295dd80b422dc49f40052021430dae76241adc'
HARTMANN_MODEL = 'j-hartmann/emotion-english-distilroberta-base'
HARTMANN_REVISION = '0e1cd914e3d46199ed785853e12b57304e04178b'
MAX_SEQ_LEN = 512

EXISTING_FIELDS = [
    'conversation_id', 'utterance_id', 'turn_number', 'timestamp', 'text',
    'annotation_year', 'label', 'comment_has_personal_attack',
    'negative', 'neutral', 'positive', 'polarity', 'anger_score',
    'is_empty', 'truncated',
]
TOXICITY_FIELD = 'toxicity'
HARTMANN_FIELDS = [
    'emo_anger', 'emo_disgust', 'emo_fear', 'emo_joy',
    'emo_neutral', 'emo_sadness', 'emo_surprise',
]
HARTMANN_LABEL_MAP = {
    0: 'emo_anger', 1: 'emo_disgust', 2: 'emo_fear', 3: 'emo_joy',
    4: 'emo_neutral', 5: 'emo_sadness', 6: 'emo_surprise',
}
NEW_FIELDS = [TOXICITY_FIELD] + HARTMANN_FIELDS


def score_toxicity(text, tokenizer, model):
    enc = tokenizer(text, return_tensors='pt', truncation=False)
    if enc['input_ids'].shape[1] > MAX_SEQ_LEN:
        enc = tokenizer(text, return_tensors='pt', truncation=True, max_length=MAX_SEQ_LEN)
    with torch.inference_mode():
        return torch.sigmoid(model(**enc).logits[0])[0].item()


def score_hartmann(text, tokenizer, model):
    enc = tokenizer(text, return_tensors='pt', truncation=False)
    if enc['input_ids'].shape[1] > MAX_SEQ_LEN:
        enc = tokenizer(text, return_tensors='pt', truncation=True, max_length=MAX_SEQ_LEN)
    with torch.inference_mode():
        probs = torch.softmax(model(**enc).logits, dim=-1)[0]
    return {col: probs[idx].item() for idx, col in HARTMANN_LABEL_MAP.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--limit', type=int, default=0, help='Score only first N rows (testing)')
    args = parser.parse_args()

    if OUTPUT.exists():
        raise SystemExit(f'Output already exists: {OUTPUT}')
    if PARTIAL.exists() and not args.resume:
        raise SystemExit(f'Partial output exists: {PARTIAL}. Use --resume or remove it.')

    csv.field_size_limit(10_000_000)
    clock = time.monotonic()

    # Read source
    with SOURCE.open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == EXISTING_FIELDS
        rows = list(reader)
    total = len(rows) if args.limit == 0 else min(args.limit, len(rows))
    all_fields = EXISTING_FIELDS + NEW_FIELDS

    # Resume handling
    resumed_rows = 0
    if args.resume and PARTIAL.exists():
        with PARTIAL.open(encoding='utf-8', newline='') as f:
            reader = csv.DictReader(f)
            assert reader.fieldnames == all_fields
            previous = list(reader)
        resumed_rows = len(previous)
        print(f'Resuming from row {resumed_rows}', flush=True)

    # Load models
    print('Loading models...', flush=True)
    tox_tokenizer = AutoTokenizer.from_pretrained(TOXICITY_MODEL, revision=TOXICITY_REVISION)
    tox_model = AutoModelForSequenceClassification.from_pretrained(
        TOXICITY_MODEL, revision=TOXICITY_REVISION).to('cpu').eval()
    assert tox_model.config.id2label[0] == 'toxicity'

    hart_tokenizer = AutoTokenizer.from_pretrained(HARTMANN_MODEL, revision=HARTMANN_REVISION)
    hart_model = AutoModelForSequenceClassification.from_pretrained(
        HARTMANN_MODEL, revision=HARTMANN_REVISION).to('cpu').eval()

    print(f'Scoring {total} rows...', flush=True)
    score_clock = time.monotonic()

    with PARTIAL.open('a' if args.resume else 'x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=all_fields)
        if not args.resume:
            writer.writeheader()
        for i in range(resumed_rows, total):
            row = rows[i]
            out = dict(row)
            if row['is_empty'] == 'True':
                for col in NEW_FIELDS:
                    out[col] = ''
            else:
                out[TOXICITY_FIELD] = score_toxicity(row['text'], tox_tokenizer, tox_model)
                out.update(score_hartmann(row['text'], hart_tokenizer, hart_model))
            writer.writerow(out)
            done = i + 1
            if done % 50 == 0 or done == total:
                f.flush()
                elapsed = time.monotonic() - score_clock
                rate = (done - resumed_rows) / elapsed if elapsed > 0 else 0
                eta = (total - done) / rate / 60 if rate > 0 else 0
                print(f'  {done}/{total} | {rate:.1f} rows/s | ETA {eta:.1f}min', flush=True)

    # Verify
    with PARTIAL.open(encoding='utf-8', newline='') as f:
        saved = list(csv.DictReader(f))
    assert len(saved) == total
    for i, (orig, row) in enumerate(zip(rows[:total], saved)):
        for k in EXISTING_FIELDS:
            assert row[k] == orig[k], f'Row {i} field {k} changed'
        if orig['is_empty'] != 'True':
            # Hartmann probabilities should sum to ~1
            hart_sum = sum(float(row[col]) for col in HARTMANN_FIELDS)
            assert math.isclose(hart_sum, 1.0, abs_tol=1e-4)

    if args.limit == 0:
        PARTIAL.rename(OUTPUT)
        print(f'Saved: {OUTPUT}')
    else:
        print(f'Test mode: kept as {PARTIAL}')

    print(f'Done in {time.monotonic() - clock:.1f}s')


if __name__ == '__main__':
    main()
