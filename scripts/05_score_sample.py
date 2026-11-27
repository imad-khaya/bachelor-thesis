"""Step 5: Score CGA turns with sentiment and anger models.

This module is also imported by Step 6 (06_score_full.py) for its
score_turns() function and model constants.
"""

import argparse
import csv
import os
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('HF_HOME', str(ROOT / '.cache' / 'huggingface'))

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

SENTIMENT_MODEL = 'cardiffnlp/twitter-roberta-base-sentiment-latest'
SENTIMENT_REVISION = '3216a57f2a0d9c45a2e6c20157c20c49fb4bf9c7'
ANGER_MODEL = 'garrettbaber/twitter-roberta-base-anger-intensity'
ANGER_REVISION = '1c4db45f14c3eac8b04c2eda03bec9579d32982b'
CACHE = ROOT / '.cache' / 'huggingface' / 'hub'
SEED = 42
N_PER_LABEL = 10
MAX_SEQ_LEN = 512


def load_cga(path):
    csv.field_size_limit(10_000_000)
    with open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f))


def select_sample(rows):
    """Select N_PER_LABEL stable + N_PER_LABEL derailed conversations, seed-based."""
    convs = {}
    for r in rows:
        convs.setdefault(r['conversation_id'], []).append(r)

    by_label = {'stable': [], 'derailed': []}
    for cid, turns in convs.items():
        by_label[turns[0]['label']].append(cid)

    rng = random.Random(SEED)
    selected_ids = set()
    for label in ('stable', 'derailed'):
        selected_ids.update(rng.sample(sorted(by_label[label]), N_PER_LABEL))

    return [r for r in rows if r['conversation_id'] in selected_ids]


def score_turns(sample, sent_tokenizer, sent_model, sent_labels,
                anger_tokenizer, anger_model):
    """Score each turn with sentiment and anger. Returns list of scored dicts."""
    scored = []
    for row in sample:
        text = row['text']
        is_empty = not text.strip()
        truncated = False
        out = dict(row)

        if is_empty:
            out.update(negative='', neutral='', positive='', polarity='',
                       anger_score='', is_empty=True, truncated=False)
            scored.append(out)
            continue

        # Sentiment: softmax over 3 classes -> polarity = P(pos) - P(neg)
        sent_enc = sent_tokenizer(text, return_tensors='pt', truncation=False)
        if sent_enc['input_ids'].shape[1] > MAX_SEQ_LEN:
            truncated = True
            sent_enc = sent_tokenizer(text, return_tensors='pt',
                                      truncation=True, max_length=MAX_SEQ_LEN)
        with torch.inference_mode():
            probs = torch.softmax(sent_model(**sent_enc).logits, dim=-1)[0]
        scores = {sent_labels[i]: p.item() for i, p in enumerate(probs)}
        polarity = scores['positive'] - scores['negative']

        # Anger: raw regression output (no clipping)
        anger_enc = anger_tokenizer(text, return_tensors='pt', truncation=False)
        if anger_enc['input_ids'].shape[1] > MAX_SEQ_LEN:
            truncated = True
            anger_enc = anger_tokenizer(text, return_tensors='pt',
                                        truncation=True, max_length=MAX_SEQ_LEN)
        with torch.inference_mode():
            anger_score = anger_model(**anger_enc).logits.item()

        out.update(negative=scores['negative'], neutral=scores['neutral'],
                   positive=scores['positive'], polarity=polarity,
                   anger_score=anger_score, is_empty=False, truncated=truncated)
        scored.append(out)

    return scored


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--offline', action='store_true',
                        help='Use only cached model files')
    args = parser.parse_args()
    offline = dict(local_files_only=args.offline)

    rows = load_cga(ROOT / 'data' / 'processed' / 'cga_clean.csv')
    sample = select_sample(rows)
    print(f'Sample: {len(set(r["conversation_id"] for r in sample))} conversations, '
          f'{len(sample)} turns')

    sent_options = dict(revision=SENTIMENT_REVISION, cache_dir=CACHE, **offline)
    sent_tokenizer = AutoTokenizer.from_pretrained(SENTIMENT_MODEL, **sent_options)
    sent_model = AutoModelForSequenceClassification.from_pretrained(
        SENTIMENT_MODEL, **sent_options).to('cpu').eval()
    sent_labels = {int(i): lbl.lower() for i, lbl in sent_model.config.id2label.items()}

    anger_options = dict(revision=ANGER_REVISION, cache_dir=CACHE, **offline)
    anger_tokenizer = AutoTokenizer.from_pretrained(ANGER_MODEL, **anger_options)
    anger_model = AutoModelForSequenceClassification.from_pretrained(
        ANGER_MODEL, **anger_options).to('cpu').eval()

    scored = score_turns(sample, sent_tokenizer, sent_model, sent_labels,
                         anger_tokenizer, anger_model)

    non_empty = sum(1 for s in scored if not s['is_empty'])
    truncated = sum(1 for s in scored if s['truncated'])
    print(f'Scored {non_empty} turns, {len(scored) - non_empty} empty, {truncated} truncated')


if __name__ == '__main__':
    main()
