# Step 5: Sentiment and anger scoring on a 20-conversation CGA sample

## Setup

Models and revisions from Steps 3B and 4:
- Sentiment: `cardiffnlp/twitter-roberta-base-sentiment-latest` (rev `3216a57f2a0d9c45a2e6c20157c20c49fb4bf9c7`)
- Anger: `garrettbaber/twitter-roberta-base-anger-intensity` (rev `1c4db45f14c3eac8b04c2eda03bec9579d32982b`)

Python 3.13.7, PyTorch 2.14.0+cpu, Transformers 5.17.0. CPU inference, evaluation mode, gradients disabled.

## Sample selection

20 conversations selected from `cga_clean.csv` using `random.Random(42).sample()` on sorted conversation IDs: 10 stable, 10 derailed. Total: 140 turns (73 stable, 67 derailed).

## Scoring method

Each non-empty turn receives:
- **negative, neutral, positive**: softmax probabilities from the sentiment model (sum to 1.0)
- **polarity**: P(positive) - P(negative), range [-1, 1]
- **anger_score**: raw regression output from the anger model (intended scale [0, 1])

### Preprocessing decisions applied

| Situation | Handling |
| --- | --- |
| Empty/whitespace-only turns | Excluded from scoring; `is_empty=True`, score columns left blank |
| Overlength turns (> 512 tokens) | Tokenizer input truncated to 512 tokens (max_length=512); original text preserved in output; `truncated=True` |

No other text preprocessing is applied. The tokenizer handles its own encoding.

## Results

**140 total turns; 138 scored, 2 empty (excluded), 2 truncated.**

### Score ranges (138 scored turns)

| Metric | Min | Max |
| --- | ---: | ---: |
| Polarity | -0.9257 | +0.9641 |
| Anger score | 0.2541 | 0.7923 |

### Means by label

| Label | Turns scored | Mean polarity | Mean anger |
| --- | ---: | ---: | ---: |
| Stable | 73 | -0.2166 | 0.4371 |
| Derailed | 65 | -0.3365 | 0.4554 |

### Truncated turns

| Conversation | Turn | Original chars | Label |
| --- | ---: | ---: | --- |
| 172496084.48281.47463 | 9 | 140,256 | stable |
| 751607388.4168.4168 | 4 | 2,511 | derailed |

### Example conversations with turn-by-turn scores

**Stable conversation 11590681.121810.121810 (7 turns)** -- Iraq-related policy debate

| Turn | Polarity | Anger | Preview |
| ---: | ---: | ---: | --- |
| 1 | -0.423 | 0.507 | I think you need to take a serious look at the reasoning... |
| 2 | -0.406 | 0.458 | The Iraqi government of Iraq accepts the coalition troops... |
| 3 | -0.713 | 0.501 | The Iraqi government does not have control over U.S. major... |
| 4 | -0.310 | 0.481 | It doesn't matter what I believe, and I'm not pushing... |
| 5 | -0.154 | 0.492 | Oh I see, this is your definition of "resistance" is it?... |
| 6 | -0.044 | 0.460 | Yes, only nationals constitute a "resistance"... |
| 7 | -0.216 | 0.456 | A resistance movement is not defined by who is resisting... |

Polarity stays moderately negative but trends upward. Anger stays in a narrow band (0.46--0.51).

**Derailed conversation 118488229.39633.39633 (5 turns)** -- religious dispute

| Turn | Polarity | Anger | Preview |
| ---: | ---: | ---: | --- |
| 1 | -0.271 | 0.404 | I do not understand the word 'indigenous'... |
| 2 | +0.447 | 0.459 | I have heard from my grand father that Pastor Alwin... |
| 3 | -0.047 | 0.463 | Can you reply me why TPM Pastors are hatred... |
| 4 | -0.066 | 0.484 | Under UPC doctrines why do you baptize people... |
| 5 | -0.901 | 0.693 | WHY DO YOU HATE MALAYALEES? I THINK YOU ARE MORE RACIST... |

Sharp negative polarity spike and anger jump at the derailment turn (turn 5, personal attack).

**Derailed conversation 154234379.128827.128827 (9 turns)** -- historical editing dispute

| Turn | Polarity | Anger | Preview |
| ---: | ---: | ---: | --- |
| 1 | +0.033 | 0.371 | Rascia (Serbia) actually were in the title... |
| 2 | -0.031 | 0.389 | I know about that, just read this article... |
| 3 | -0.038 | 0.464 | UUUUUhh the 'idea'? Quote me some lines... |
| 4 | -0.898 | 0.617 | What are you doing here?! Your destrucive edits... |
| 5 | +0.962 | 0.456 | COOL! Present me the line!!!!!!!!!! |
| 6 | +0.084 | 0.362 | Codex diplomaticus Regni Croatiae... |
| 7 | -0.200 | 0.358 | ("Cool"? LOL!) Why have you not responded... |
| 8 | -0.514 | 0.495 | That is not what I asked... |
| 9 | -0.712 | 0.506 | Giove, this is getting pretty stupid... |

Turn 4 shows a major negative spike and anger jump. Turn 5 is scored as strongly positive -- the exclamation marks and "COOL!" are classified as positive sentiment despite being sarcastic. This is a known limitation of sentiment models on sarcasm.

## Observations

1. **Sarcasm misclassification**: Turn 5 of conversation 154234379 ("COOL! Present me the line!!!!!!!!!!") scores polarity +0.962, the highest in the sample. The text is sarcastic, not genuinely positive. The sentiment model has no sarcasm detection. This is a known limitation, not a bug to fix.

2. **Anger baseline**: Even neutral turns produce anger scores around 0.35--0.45, consistent with the Step 4 observation that the model's baseline is not zero.

3. **Derailed conversations show sharper transitions**: The derailed examples show larger turn-to-turn polarity swings around the attack turn compared to stable conversations. This is descriptive -- no statistical claims are made from 20 conversations.

4. **One extremely long turn**: Conversation 172496084 turn 9 has 140,256 characters. It was truncated to 512 tokens for model input. The original text is preserved.

## Files

- `scripts/score_sample.py`: scoring script (reads `cga_clean.csv`, writes scored sample)
- `data/processed/cga_sample_scored.csv`: 140 rows, 15 columns (original 8 + negative, neutral, positive, polarity, anger_score, is_empty, truncated)
- `.docs/step_5_run.json`: run metadata (seed, models, revisions, conversation IDs, counts)
- `.docs/step_5_sample_scoring.md`: this report

Reproduce:

```powershell
.\.venv\Scripts\python.exe scripts/score_sample.py --offline
```

## Short summary

Sentiment and anger models were run on a reproducible 20-conversation sample (10 stable, 10 derailed, seed=42) from `cga_clean.csv`. 138 of 140 turns were scored; 2 empty turns were excluded and 2 overlength turns were truncated (input only). The scored sample is saved separately; `cga_clean.csv` was not modified. Derailed conversations showed sharper polarity and anger transitions around attack turns. Sarcasm misclassification was observed. No volatility was calculated.
