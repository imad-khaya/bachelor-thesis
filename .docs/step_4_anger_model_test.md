# Step 4: Anger-intensity model test

## Setup

Loaded `garrettbaber/twitter-roberta-base-anger-intensity` locally using Transformers; pinned revision `1c4db45f14c3eac8b04c2eda03bec9579d32982b`. Python 3.13.7, PyTorch 2.14.0+cpu, Transformers 5.17.0; CPU, evaluation mode, gradients disabled. No training or fine-tuning. No random sampling is used.

Six fixed hand-written sentences were passed directly to the model tokenizer without custom preprocessing or truncation. The script never reads CGA.

## Score definition and range

The downloaded configuration declares `problem_type="regression"` and one output labelled `target`. Score = `model(**inputs).logits[0, 0]`, the native regression prediction. No softmax, sigmoid, rescaling, clipping, or classification thresholds are applied.

The [official model card](https://huggingface.co/garrettbaber/twitter-roberta-base-anger-intensity) identifies SemEval-2018 EI-reg fine-tuning and warns that hosted API values can be inaccurate. We use direct local inference. The [SemEval task paper](https://saifmohammad.com/WebDocs/semeval2018-task1.pdf) defines the target scale as 0 (least anger) to 1 (most anger). Higher predictions indicate greater estimated anger intensity, not a probability that anger is present.

The actual RoBERTa regression head ends in a linear layer with no bounded output activation (checked in the installed Transformers implementation). Thus [0, 1] is the intended target scale, not a guaranteed output range; predictions outside it are possible. No policy for modifying such predictions is introduced.

## Results

Low/medium/high are intended example descriptions, not model classes, approved cutoffs, or validated annotations.

| Intended anger | Sentence | Raw anger score |
| --- | --- | ---: |
| low | Thank you for explaining. I understand your point. | 0.360393 |
| low | The meeting starts at three this afternoon. | 0.348439 |
| medium | I am annoyed that you ignored my suggestion again. | 0.655374 |
| medium | This is frustrating, and I wish you would listen to me. | 0.575936 |
| high | I am furious! Your disgusting behavior is completely unacceptable! | 0.782340 |
| high | I am absolutely livid that you lied to me again! | 0.801755 |

Observed range across these six examples: **0.348439 to 0.801755**. Outputs outside [0, 1]: 0. All outputs were finite scalars.

## Limitations and files

This is a functionality check, not evidence of accuracy or calibration on Wikipedia discussions. Tweet-based training differs from CGA. Any later clipping, normalization or handling of empty/overlength CGA text requires a separate decision.

- `scripts/test_anger.py`: inference script and fixed examples.
- `.cache/huggingface/`: local model/tokenizer cache; existing `.venv` reused without installing new dependencies.
- `.docs/step_4_anger_run.json`: full-precision scores, model revision, formula and runtime versions.
- `.docs/step_4_anger_model_test.md`: this report.

Reproduce from the project root after download:

```powershell
.\.venv\Scripts\python.exe scripts/test_anger.py --offline
```

## Short summary

The anger-intensity model was loaded locally and tested on six sentences. Scores ranged from 0.348 to 0.802. Its intended scale runs from low anger near 0 to high anger near 1, but its raw regression output is not strictly bounded. All scores are reported unchanged. CGA was not processed or modified, and no training or preprocessing was performed.
