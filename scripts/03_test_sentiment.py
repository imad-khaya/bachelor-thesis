"""Step 3: Validate sentiment model on hand-written test sentences.

Loads the Cardiff RoBERTa sentiment model and runs inference on 8 examples
covering positive, negative, neutral, and mixed sentiment. Prints results.
"""

import argparse
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('HF_HOME', str(ROOT / '.cache' / 'huggingface'))

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

MODEL = 'cardiffnlp/twitter-roberta-base-sentiment-latest'
REVISION = '3216a57f2a0d9c45a2e6c20157c20c49fb4bf9c7'
CACHE = ROOT / '.cache' / 'huggingface' / 'hub'

TESTS = [
    ('positive', 'Thank you for your help. Your explanation was excellent!'),
    ('positive', 'I love this idea and I am happy with the result.'),
    ('negative', 'This is a terrible idea and I am very disappointed.'),
    ('negative', 'Your reply was rude and completely unhelpful.'),
    ('neutral', 'The meeting is scheduled for Tuesday at three o\'clock.'),
    ('neutral', 'The article contains five sections and two tables.'),
    ('mixed', 'The explanation was helpful, but the rude tone was disappointing.'),
    ('mixed', 'I like the new introduction, but I strongly dislike the conclusion.'),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    options = dict(revision=REVISION, cache_dir=CACHE, local_files_only=args.offline)

    tokenizer = AutoTokenizer.from_pretrained(MODEL, **options)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL, **options).to('cpu').eval()
    labels = {int(i): label.lower() for i, label in model.config.id2label.items()}
    assert set(labels.values()) == {'negative', 'neutral', 'positive'}

    print(f'Model: {MODEL} (rev: {REVISION[:8]})')
    print(f'{"Type":<10} {"Negative":>10} {"Neutral":>10} {"Positive":>10} {"Polarity":>10}')
    print('-' * 55)

    for category, text in TESTS:
        inputs = tokenizer(text, return_tensors='pt', truncation=False)
        with torch.inference_mode():
            probs = torch.softmax(model(**inputs).logits, dim=-1)[0]
        assert torch.isfinite(probs).all()
        assert abs(probs.sum().item() - 1.0) < 1e-6
        scores = {labels[i]: p.item() for i, p in enumerate(probs)}
        polarity = scores['positive'] - scores['negative']
        assert -1 <= polarity <= 1
        print(f'{category:<10} {scores["negative"]:10.4f} {scores["neutral"]:10.4f} '
              f'{scores["positive"]:10.4f} {polarity:+10.4f}  {text[:50]}')


if __name__ == '__main__':
    main()
