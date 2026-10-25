"""Step 3B: inference on hand-written examples only; never reads CGA."""

import argparse
import csv
import json
import os
from pathlib import Path
import platform

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('HF_HOME', str(ROOT / '.cache' / 'huggingface'))

import torch
import transformers
from transformers import AutoConfig, AutoModelForSequenceClassification, AutoTokenizer

MODEL = 'cardiffnlp/twitter-roberta-base-sentiment-latest'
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
    parser.add_argument('--offline', action='store_true', help='Use only cached model files')
    args = parser.parse_args()
    docs = ROOT / '.docs'
    metadata_file = docs / 'step_3b_sentiment_run.json'
    revision = json.loads(metadata_file.read_text())['revision'] if metadata_file.exists() else 'main'
    config = AutoConfig.from_pretrained(MODEL, revision=revision, cache_dir=CACHE,
                                        local_files_only=args.offline)
    revision = config._commit_hash
    assert revision, 'A resolved model revision is required for reproducibility'
    options = dict(revision=revision, cache_dir=CACHE, local_files_only=args.offline)
    tokenizer = AutoTokenizer.from_pretrained(MODEL, **options)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL, **options)
    model.to('cpu').eval()
    labels = {int(i): label.lower() for i, label in model.config.id2label.items()}
    assert set(labels.values()) == {'negative', 'neutral', 'positive'}, labels
    results = []
    for category, text in TESTS:
        # Pass the exact input string to the model tokenizer. No truncation or normalization.
        inputs = tokenizer(text, return_tensors='pt', truncation=False)
        if inputs['input_ids'].shape[1] > tokenizer.model_max_length:
            raise ValueError('Overlength input requires an explicit handling decision')
        with torch.inference_mode():
            probabilities = torch.softmax(model(**inputs).logits, dim=-1)[0]
        assert torch.isfinite(probabilities).all()
        assert abs(probabilities.sum().item() - 1.0) < 1e-6
        scores = {labels[i]: p.item() for i, p in enumerate(probabilities)}
        polarity = scores['positive'] - scores['negative']
        assert -1 <= polarity <= 1
        results.append(dict(category=category, text=text, **scores, polarity=polarity))
    with (docs / 'step_3b_sentiment_results.csv').open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    metadata = dict(model=MODEL, revision=revision, python=platform.python_version(),
                    torch=torch.__version__, transformers=transformers.__version__,
                    device='cpu', id2label=labels)
    metadata_file.write_text(json.dumps(metadata, indent=2) + '\n', encoding='utf-8')
    lines = ['# Step 3B: Sentiment model setup and test', '',
             f'Model: `{MODEL}`. Revision: `{revision}`.', '',
             '## Setup and method', '',
             f'Python {metadata["python"]}, PyTorch {metadata["torch"]}, Transformers {metadata["transformers"]}; inference on CPU in evaluation mode with gradients disabled.', '',
             'Model and tokenizer were loaded using Hugging Face Transformers. Full class probabilities are obtained by softmax over logits; polarity = P(positive) - P(negative). Inputs are hand-written examples passed directly to the tokenizer, with no custom preprocessing and no truncation. The tokenizer performs its normal model-required encoding. No CGA files are read by this script.', '',
             '## Test results', '',
             'Categories describe the intended example type, not validated ground truth. Probabilities below are rounded to six decimals; the CSV retains full exported precision.', '',
             '| Type | Sentence | Negative | Neutral | Positive | Polarity |',
             '| --- | --- | ---: | ---: | ---: | ---: |']
    for r in results:
        lines.append(f'| {r["category"]} | {r["text"]} | {r["negative"]:.6f} | {r["neutral"]:.6f} | {r["positive"]:.6f} | {r["polarity"]:.6f} |')
    lines += ['', '## Files and reproduction', '',
              '- `scripts/test_sentiment.py`: inference script with eight fixed examples.',
              '- `.venv/`: isolated Python environment; `requirements-sentiment.txt` records installed package versions.',
              '- `.cache/huggingface/`: downloaded model and tokenizer cache.',
              '- `.docs/step_3b_sentiment_results.csv`: probabilities and polarity for each sentence.',
              '- `.docs/step_3b_sentiment_run.json`: model revision, label mapping and runtime versions; subsequent runs reuse this revision.', '',
              'Repeat the test from the project root using the cached model:', '',
              '```powershell', '.\\.venv\\Scripts\\python.exe scripts/test_sentiment.py --offline', '```', '',
              'Checked that all probabilities are finite and sum to one, the class mapping is correct, and polarity stays within [-1, 1]. This small functionality test does not establish accuracy or calibration on CGA. Mixed sentiment has no dedicated output class; it can be represented by unequal probabilities and need not produce zero polarity.', '',
              '## Sources', '',
              '- [Official model card](https://huggingface.co/cardiffnlp/twitter-roberta-base-sentiment-latest): class definitions and probability-based inference.',
              '- [Transformers installation and cache documentation](https://huggingface.co/docs/transformers/installation).', '',
              '## Short summary', '',
              'The requested pretrained sentiment model and tokenizer were set up and tested on eight hand-written sentences covering positive, negative, neutral and mixed sentiment. Each result includes all three probabilities and the requested polarity score. The table above records the actual outputs.', '',
              'Observed polarity ranges: ' + '; '.join(
                  f'{category}: {min(r["polarity"] for r in results if r["category"] == category):+.3f} to '
                  f'{max(r["polarity"] for r in results if r["category"] == category):+.3f}'
                  for category in ['positive', 'negative', 'neutral', 'mixed']) + '.', '',
              'This was inference only: no training, fine-tuning, CGA processing, dataset changes or volatility calculations were performed. No custom text preprocessing was added.']
    (docs / 'step_3b_sentiment_test.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
