"""Step 5: score a 20-conversation CGA sample with sentiment and anger models."""

import argparse
import csv
import json
import os
from pathlib import Path
import platform

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('HF_HOME', str(ROOT / '.cache' / 'huggingface'))
csv.field_size_limit(10_000_000)

import torch
import transformers
from transformers import AutoConfig, AutoModelForSequenceClassification, AutoTokenizer

SENT_MODEL = 'cardiffnlp/twitter-roberta-base-sentiment-latest'
ANGER_MODEL = 'garrettbaber/twitter-roberta-base-anger-intensity'
CACHE = ROOT / '.cache' / 'huggingface' / 'hub'
SAMPLE_SEED = 42
N_PER_CLASS = 10
MAX_TOKENS = 514  # RoBERTa max_position_embeddings (includes <s> and </s>)


def load_cga():
    with open(ROOT / 'data' / 'processed' / 'cga_clean.csv', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def sample_conversations(rows):
    """Select N_PER_CLASS stable + N_PER_CLASS derailed conversations, fixed seed."""
    import random
    convs = {}
    for r in rows:
        convs.setdefault(r['conversation_id'], r['label'])
    stable = sorted(c for c, l in convs.items() if l == 'stable')
    derailed = sorted(c for c, l in convs.items() if l == 'derailed')
    rng = random.Random(SAMPLE_SEED)
    picked = set(rng.sample(stable, N_PER_CLASS) + rng.sample(derailed, N_PER_CLASS))
    return [r for r in rows if r['conversation_id'] in picked]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    local = args.offline

    # Load models
    sent_rev = json.loads((ROOT / '.docs' / 'step_3b_sentiment_run.json').read_text())['revision']
    anger_rev = '1c4db45f14c3eac8b04c2eda03bec9579d32982b'

    sent_opts = dict(revision=sent_rev, cache_dir=CACHE, local_files_only=local)
    sent_tokenizer = AutoTokenizer.from_pretrained(SENT_MODEL, **sent_opts)
    sent_model = AutoModelForSequenceClassification.from_pretrained(SENT_MODEL, **sent_opts).to('cpu').eval()
    sent_labels = {int(i): l.lower() for i, l in sent_model.config.id2label.items()}

    anger_opts = dict(revision=anger_rev, cache_dir=CACHE, local_files_only=local)
    anger_tokenizer = AutoTokenizer.from_pretrained(ANGER_MODEL, **anger_opts)
    anger_model = AutoModelForSequenceClassification.from_pretrained(ANGER_MODEL, **anger_opts).to('cpu').eval()

    # Load and sample data
    rows = load_cga()
    sample = sample_conversations(rows)
    print(f'Sample: {len(sample)} turns from {len(set(r["conversation_id"] for r in sample))} conversations')

    # Score each turn
    results = []
    empty_count = 0
    truncated_count = 0
    for r in sample:
        out = dict(
            conversation_id=r['conversation_id'],
            utterance_id=r['utterance_id'],
            turn_number=int(r['turn_number']),
            timestamp=r['timestamp'],
            text=r['text'],
            label=r['label'],
            comment_has_personal_attack=r['comment_has_personal_attack'],
        )

        if not r['text'].strip():
            empty_count += 1
            out.update(negative='', neutral='', positive='', polarity='',
                       anger_score='', scored=False, truncated=False, excluded_reason='empty')
            results.append(out)
            continue

        # Sentiment
        sent_inputs = sent_tokenizer(r['text'], return_tensors='pt', truncation=True,
                                     max_length=MAX_TOKENS)
        sent_truncated = len(sent_tokenizer(r['text'], truncation=False)['input_ids']) > MAX_TOKENS
        with torch.inference_mode():
            probs = torch.softmax(sent_model(**sent_inputs).logits, dim=-1)[0]
        scores = {sent_labels[i]: p.item() for i, p in enumerate(probs)}

        # Anger
        anger_inputs = anger_tokenizer(r['text'], return_tensors='pt', truncation=True,
                                       max_length=MAX_TOKENS)
        with torch.inference_mode():
            anger_out = anger_model(**anger_inputs).logits[0, 0].item()

        if sent_truncated:
            truncated_count += 1

        out.update(
            negative=scores['negative'],
            neutral=scores['neutral'],
            positive=scores['positive'],
            polarity=scores['positive'] - scores['negative'],
            anger_score=anger_out,
            scored=True,
            truncated=sent_truncated,
            excluded_reason='',
        )
        results.append(out)

    # Check conversations with fewer than 2 scored turns
    from collections import Counter
    scored_per_conv = Counter()
    for r in results:
        if r['scored']:
            scored_per_conv[r['conversation_id']] += 1
    all_convs = set(r['conversation_id'] for r in results)
    sparse = [c for c in all_convs if scored_per_conv.get(c, 0) < 2]

    # Save scored sample
    out_path = ROOT / 'data' / 'processed' / 'cga_sample_scored.csv'
    fieldnames = list(results[0].keys())
    with open(out_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    # Save metadata
    meta = dict(
        step='5',
        sentiment_model=SENT_MODEL, sentiment_revision=sent_rev,
        anger_model=ANGER_MODEL, anger_revision=anger_rev,
        sample_seed=SAMPLE_SEED, n_per_class=N_PER_CLASS,
        max_tokens=MAX_TOKENS,
        total_turns=len(results),
        scored_turns=sum(1 for r in results if r['scored']),
        empty_excluded=empty_count,
        truncated_turns=truncated_count,
        convs_with_fewer_than_2_scored=sparse,
        python=platform.python_version(),
        torch=torch.__version__,
        transformers=transformers.__version__,
    )
    (ROOT / '.docs' / 'step_5_sample_run.json').write_text(
        json.dumps(meta, indent=2) + '\n', encoding='utf-8')

    print(f'Scored: {meta["scored_turns"]}, empty excluded: {empty_count}, truncated: {truncated_count}')
    print(f'Conversations with <2 scored turns: {sparse}')
    print(f'Output: {out_path}')
    print(json.dumps(meta, indent=2))


if __name__ == '__main__':
    main()
