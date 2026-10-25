"""Step 5: Score a reproducible 20-conversation CGA sample with sentiment and anger models."""

import argparse
import csv
import json
import os
import random
import sys
from pathlib import Path
import platform

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('HF_HOME', str(ROOT / '.cache' / 'huggingface'))

import torch
import transformers
from transformers import (AutoConfig, AutoModelForSequenceClassification,
                          AutoTokenizer)

SENTIMENT_MODEL = 'cardiffnlp/twitter-roberta-base-sentiment-latest'
SENTIMENT_REVISION = '3216a57f2a0d9c45a2e6c20157c20c49fb4bf9c7'
ANGER_MODEL = 'garrettbaber/twitter-roberta-base-anger-intensity'
ANGER_REVISION = '1c4db45f14c3eac8b04c2eda03bec9579d32982b'
CACHE = ROOT / '.cache' / 'huggingface' / 'hub'
SEED = 42
N_PER_LABEL = 10
# RoBERTa max_position_embeddings=514, positions start at offset 2,
# so max total sequence length (including special tokens) is 512.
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
        label = turns[0]['label']
        by_label[label].append(cid)

    rng = random.Random(SEED)
    selected_ids = set()
    for label in ('stable', 'derailed'):
        pool = sorted(by_label[label])
        chosen = rng.sample(pool, N_PER_LABEL)
        selected_ids.update(chosen)

    sample = [r for r in rows if r['conversation_id'] in selected_ids]
    return sample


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

        # Tokenize for sentiment (check length, truncate if needed)
        sent_enc = sent_tokenizer(text, return_tensors='pt', truncation=False)
        n_tokens = sent_enc['input_ids'].shape[1]
        if n_tokens > MAX_SEQ_LEN:
            truncated = True
            sent_enc = sent_tokenizer(text, return_tensors='pt',
                                      truncation=True, max_length=MAX_SEQ_LEN)

        with torch.inference_mode():
            probs = torch.softmax(sent_model(**sent_enc).logits, dim=-1)[0]
        scores = {sent_labels[i]: p.item() for i, p in enumerate(probs)}
        polarity = scores['positive'] - scores['negative']

        # Tokenize for anger (check length, truncate if needed)
        anger_enc = anger_tokenizer(text, return_tensors='pt', truncation=False)
        n_anger = anger_enc['input_ids'].shape[1]
        if n_anger > MAX_SEQ_LEN:
            truncated = True
            anger_enc = anger_tokenizer(text, return_tensors='pt',
                                        truncation=True, max_length=MAX_SEQ_LEN)

        with torch.inference_mode():
            anger_out = anger_model(**anger_enc).logits
        anger_score = anger_out.item()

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

    print('Loading CGA data...')
    rows = load_cga(ROOT / 'data' / 'processed' / 'cga_clean.csv')

    print('Selecting 20-conversation sample (seed=%d)...' % SEED)
    sample = select_sample(rows)
    conv_ids = sorted(set(r['conversation_id'] for r in sample))
    labels = {cid: next(r['label'] for r in sample if r['conversation_id'] == cid)
              for cid in conv_ids}
    stable_n = sum(1 for v in labels.values() if v == 'stable')
    derailed_n = sum(1 for v in labels.values() if v == 'derailed')
    print(f'  {len(conv_ids)} conversations ({stable_n} stable, {derailed_n} derailed), {len(sample)} turns')

    print('Loading sentiment model...')
    sent_options = dict(revision=SENTIMENT_REVISION, cache_dir=CACHE, **offline)
    sent_tokenizer = AutoTokenizer.from_pretrained(SENTIMENT_MODEL, **sent_options)
    sent_model = AutoModelForSequenceClassification.from_pretrained(
        SENTIMENT_MODEL, **sent_options).to('cpu').eval()
    sent_labels = {int(i): lbl.lower() for i, lbl in sent_model.config.id2label.items()}

    print('Loading anger model...')
    anger_options = dict(revision=ANGER_REVISION, cache_dir=CACHE, **offline)
    anger_tokenizer = AutoTokenizer.from_pretrained(ANGER_MODEL, **anger_options)
    anger_model = AutoModelForSequenceClassification.from_pretrained(
        ANGER_MODEL, **anger_options).to('cpu').eval()

    print('Scoring turns...')
    scored = score_turns(sample, sent_tokenizer, sent_model, sent_labels,
                         anger_tokenizer, anger_model)

    # Save scored sample
    out_path = ROOT / 'data' / 'processed' / 'cga_sample_scored.csv'
    fieldnames = ['conversation_id', 'utterance_id', 'turn_number', 'timestamp',
                  'text', 'annotation_year', 'label', 'comment_has_personal_attack',
                  'negative', 'neutral', 'positive', 'polarity', 'anger_score',
                  'is_empty', 'truncated']
    with open(out_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(scored)
    print(f'Saved scored sample: {out_path} ({len(scored)} rows)')

    # Save run metadata
    meta = dict(
        step='5',
        seed=SEED,
        n_stable=stable_n,
        n_derailed=derailed_n,
        total_turns=len(scored),
        empty_turns=sum(1 for s in scored if s['is_empty']),
        truncated_turns=sum(1 for s in scored if s['truncated']),
        max_seq_len=MAX_SEQ_LEN,
        sentiment_model=SENTIMENT_MODEL,
        sentiment_revision=SENTIMENT_REVISION,
        anger_model=ANGER_MODEL,
        anger_revision=ANGER_REVISION,
        python=platform.python_version(),
        torch=torch.__version__,
        transformers=transformers.__version__,
        device='cpu',
        conversation_ids={cid: labels[cid] for cid in conv_ids},
    )
    meta_path = ROOT / '.docs' / 'step_5_run.json'
    meta_path.write_text(json.dumps(meta, indent=2) + '\n', encoding='utf-8')
    print(f'Saved metadata: {meta_path}')

    # Print summary
    non_empty = [s for s in scored if not s['is_empty']]
    print(f'\nSummary: {len(non_empty)} scored turns, '
          f'{meta["empty_turns"]} empty (excluded), '
          f'{meta["truncated_turns"]} truncated')

    # Print a few complete conversations
    print('\n' + '=' * 80)
    print('SAMPLE CONVERSATIONS WITH SCORES')
    print('=' * 80)
    show_ids = conv_ids[:6]  # Show first 6 conversations
    for cid in show_ids:
        turns = [s for s in scored if s['conversation_id'] == cid]
        print(f'\n--- Conversation {cid} ({turns[0]["label"]}) ---')
        for t in turns:
            tn = t['turn_number']
            if t['is_empty']:
                print(f'  Turn {tn}: [empty - excluded from scoring]')
            else:
                text_preview = t['text'][:80].replace('\n', ' ')
                if len(t['text']) > 80:
                    text_preview += '...'
                trunc = ' [TRUNCATED]' if t['truncated'] else ''
                print(f'  Turn {tn}: neg={float(t["negative"]):.4f} neu={float(t["neutral"]):.4f} '
                      f'pos={float(t["positive"]):.4f} pol={float(t["polarity"]):+.4f} '
                      f'anger={float(t["anger_score"]):.4f}{trunc}')
                print(f'         "{text_preview.encode("ascii", errors="replace").decode()}"')


if __name__ == '__main__':
    main()
