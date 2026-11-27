"""Step 4: Validate anger model on hand-written test sentences.

Loads the Baber anger-intensity regression model and runs inference
on 6 examples covering low, medium, and high anger. Prints results.
"""

import argparse
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('HF_HOME', str(ROOT / '.cache' / 'huggingface'))

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

MODEL = 'garrettbaber/twitter-roberta-base-anger-intensity'
REVISION = '1c4db45f14c3eac8b04c2eda03bec9579d32982b'
CACHE = ROOT / '.cache' / 'huggingface' / 'hub'

TESTS = [
    ('low', 'Thank you for explaining. I understand your point.'),
    ('low', 'The meeting starts at three this afternoon.'),
    ('medium', 'I am annoyed that you ignored my suggestion again.'),
    ('medium', 'This is frustrating, and I wish you would listen to me.'),
    ('high', 'I am furious! Your disgusting behavior is completely unacceptable!'),
    ('high', 'I am absolutely livid that you lied to me again!'),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    options = dict(revision=REVISION, cache_dir=CACHE, local_files_only=args.offline)

    tokenizer = AutoTokenizer.from_pretrained(MODEL, **options)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL, **options).to('cpu').eval()
    assert model.config.num_labels == 1 and model.config.problem_type == 'regression'

    print(f'Model: {MODEL} (rev: {REVISION[:8]})')
    print(f'{"Intended":<10} {"Score":>10}  Sentence')
    print('-' * 60)

    for intended, text in TESTS:
        inputs = tokenizer(text, return_tensors='pt', truncation=False)
        with torch.inference_mode():
            output = model(**inputs).logits
        assert output.shape == (1, 1) and torch.isfinite(output).all()
        print(f'{intended:<10} {output.item():10.4f}  {text}')


if __name__ == '__main__':
    main()
