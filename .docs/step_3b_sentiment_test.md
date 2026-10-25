# Step 3B: Sentiment model setup and test

Model: `cardiffnlp/twitter-roberta-base-sentiment-latest`. Revision: `3216a57f2a0d9c45a2e6c20157c20c49fb4bf9c7`.

## Setup and method

Python 3.13.7, PyTorch 2.14.0+cpu, Transformers 5.17.0; inference on CPU in evaluation mode with gradients disabled.

Model and tokenizer were loaded using Hugging Face Transformers. Full class probabilities are obtained by softmax over logits; polarity = P(positive) - P(negative). Inputs are hand-written examples passed directly to the tokenizer, with no custom preprocessing and no truncation. The tokenizer performs its normal model-required encoding. No CGA files are read by this script.

## Test results

Categories describe the intended example type, not validated ground truth. Probabilities below are rounded to six decimals; the CSV retains full exported precision.

| Type | Sentence | Negative | Neutral | Positive | Polarity |
| --- | --- | ---: | ---: | ---: | ---: |
| positive | Thank you for your help. Your explanation was excellent! | 0.003702 | 0.010191 | 0.986107 | 0.982405 |
| positive | I love this idea and I am happy with the result. | 0.002938 | 0.007159 | 0.989903 | 0.986965 |
| negative | This is a terrible idea and I am very disappointed. | 0.948994 | 0.043876 | 0.007130 | -0.941865 |
| negative | Your reply was rude and completely unhelpful. | 0.928315 | 0.064746 | 0.006940 | -0.921375 |
| neutral | The meeting is scheduled for Tuesday at three o'clock. | 0.011347 | 0.952842 | 0.035811 | 0.024465 |
| neutral | The article contains five sections and two tables. | 0.018624 | 0.952368 | 0.029008 | 0.010384 |
| mixed | The explanation was helpful, but the rude tone was disappointing. | 0.795965 | 0.187392 | 0.016643 | -0.779323 |
| mixed | I like the new introduction, but I strongly dislike the conclusion. | 0.814127 | 0.169731 | 0.016142 | -0.797985 |

## Files and reproduction

- `scripts/test_sentiment.py`: inference script with eight fixed examples.
- `.venv/`: isolated Python environment; `requirements-sentiment.txt` records installed package versions.
- `.cache/huggingface/`: downloaded model and tokenizer cache.
- `.docs/step_3b_sentiment_results.csv`: probabilities and polarity for each sentence.
- `.docs/step_3b_sentiment_run.json`: model revision, label mapping and runtime versions; subsequent runs reuse this revision.

Repeat the test from the project root using the cached model:

```powershell
.\.venv\Scripts\python.exe scripts/test_sentiment.py --offline
```

Checked that all probabilities are finite and sum to one, the class mapping is correct, and polarity stays within [-1, 1]. This small functionality test does not establish accuracy or calibration on CGA. Mixed sentiment has no dedicated output class; it can be represented by unequal probabilities and need not produce zero polarity.

## Sources

- [Official model card](https://huggingface.co/cardiffnlp/twitter-roberta-base-sentiment-latest): class definitions and probability-based inference.
- [Transformers installation and cache documentation](https://huggingface.co/docs/transformers/installation).

## Short summary

The requested pretrained sentiment model and tokenizer were set up and tested on eight hand-written sentences covering positive, negative, neutral and mixed sentiment. Each result includes all three probabilities and the requested polarity score. The table above records the actual outputs.

Observed polarity ranges: positive: +0.982 to +0.987; negative: -0.942 to -0.921; neutral: +0.010 to +0.024; mixed: -0.798 to -0.779.

This was inference only: no training, fine-tuning, CGA processing, dataset changes or volatility calculations were performed. No custom text preprocessing was added.
