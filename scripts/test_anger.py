"""Step 4: local anger-regression inference on six hand-written sentences only."""

import argparse
import json
import os
from pathlib import Path
import platform

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('HF_HOME', str(ROOT / '.cache' / 'huggingface'))

import torch
import transformers
from transformers import AutoModelForSequenceClassification, AutoTokenizer

MODEL = 'garrettbaber/twitter-roberta-base-anger-intensity'
REVISION = '1c4db45f14c3eac8b04c2eda03bec9579d32982b'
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
    options = dict(revision=REVISION, cache_dir=ROOT / '.cache' / 'huggingface' / 'hub',
                   local_files_only=args.offline)
    tokenizer = AutoTokenizer.from_pretrained(MODEL, **options)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL, **options).to('cpu').eval()
    assert model.config.num_labels == 1 and model.config.problem_type == 'regression'
    results = []
    for intended, text in TESTS:
        inputs = tokenizer(text, return_tensors='pt', truncation=False)
        if inputs['input_ids'].shape[1] > tokenizer.model_max_length:
            raise ValueError('Overlength input requires a handling decision; stopping')
        with torch.inference_mode():
            output = model(**inputs).logits
        assert output.shape == (1, 1) and torch.isfinite(output).all()
        results.append(dict(intended_anger=intended, text=text, anger_score=output.item()))
    metadata = dict(model=MODEL, revision=REVISION, python=platform.python_version(),
                    torch=torch.__version__, transformers=transformers.__version__,
                    device='cpu', formula='anger_score = model(**inputs).logits[0, 0]',
                    results=results)
    docs = ROOT / '.docs'
    (docs / 'step_4_anger_run.json').write_text(json.dumps(metadata, indent=2) + '\n', encoding='utf-8')
    lo, hi = min(r['anger_score'] for r in results), max(r['anger_score'] for r in results)
    lines = ['# Step 4: Anger-intensity model test', '', '## Setup', '',
             f'Loaded `{MODEL}` locally using Transformers; pinned revision `{REVISION}`. '
             f'Python {metadata["python"]}, PyTorch {metadata["torch"]}, Transformers {metadata["transformers"]}; CPU, evaluation mode, gradients disabled. No training or fine-tuning. No random sampling is used.', '',
             'Six fixed hand-written sentences were passed directly to the model tokenizer without custom preprocessing or truncation. The script never reads CGA.', '',
             '## Score definition and range', '',
             'The downloaded configuration declares `problem_type="regression"` and one output labelled `target`. '
             'Score = `model(**inputs).logits[0, 0]`, the native regression prediction. No softmax, sigmoid, rescaling, clipping, or classification thresholds are applied.', '',
             'The [official model card](https://huggingface.co/garrettbaber/twitter-roberta-base-anger-intensity) identifies SemEval-2018 EI-reg fine-tuning and warns that hosted API values can be inaccurate. We use direct local inference. '
             'The [SemEval task paper](https://saifmohammad.com/WebDocs/semeval2018-task1.pdf) defines the target scale as 0 (least anger) to 1 (most anger). Higher predictions indicate greater estimated anger intensity, not a probability that anger is present.', '',
             'The actual RoBERTa regression head ends in a linear layer with no bounded output activation (checked in the installed Transformers implementation). Thus [0, 1] is the intended target scale, not a guaranteed output range; predictions outside it are possible. No policy for modifying such predictions is introduced.', '',
             '## Results', '',
             'Low/medium/high are intended example descriptions, not model classes, approved cutoffs, or validated annotations.', '',
             '| Intended anger | Sentence | Raw anger score |', '| --- | --- | ---: |']
    for r in results:
        lines.append(f'| {r["intended_anger"]} | {r["text"]} | {r["anger_score"]:.6f} |')
    lines += ['', f'Observed range across these six examples: **{lo:.6f} to {hi:.6f}**. '
              f'Outputs outside [0, 1]: {sum(not 0 <= r["anger_score"] <= 1 for r in results)}. All outputs were finite scalars.', '',
              '## Limitations and files', '',
              'This is a functionality check, not evidence of accuracy or calibration on Wikipedia discussions. Tweet-based training differs from CGA. Any later clipping, normalization or handling of empty/overlength CGA text requires a separate decision.', '',
              '- `scripts/test_anger.py`: inference script and fixed examples.',
              '- `.cache/huggingface/`: local model/tokenizer cache; existing `.venv` reused without installing new dependencies.',
              '- `.docs/step_4_anger_run.json`: full-precision scores, model revision, formula and runtime versions.',
              '- `.docs/step_4_anger_model_test.md`: this report.', '',
              'Reproduce from the project root after download:', '',
              '```powershell', '.\\.venv\\Scripts\\python.exe scripts/test_anger.py --offline', '```', '',
              '## Short summary', '',
              f'The anger-intensity model was loaded locally and tested on six sentences. Scores ranged from {lo:.3f} to {hi:.3f}. '
              'Its intended scale runs from low anger near 0 to high anger near 1, but its raw regression output is not strictly bounded. All scores are reported unchanged. CGA was not processed or modified, and no training or preprocessing was performed.']
    (docs / 'step_4_anger_model_test.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(json.dumps(metadata, indent=2))


if __name__ == '__main__':
    main()
