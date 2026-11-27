# Data

## Raw data

The CGA-WIKI corpus (Conversations Gone Awry) is in `raw/conversations-gone-awry-corpus/`.

- **Source:** [Cornell ConvoKit](https://convokit.cornell.edu/documentation/awry.html)
- **Downloaded:** 2026-09-27, both annotation rounds (2018 and 2019)
- **Archive SHA-256:** `84e2d1ac60a3269251b5e175e549fc65cec875fdc926f99172b5b70d3ca1b122`

Key files:
- `utterances.jsonl` — one JSON object per utterance (text, timestamps, reply links)
- `conversations.json` — conversation metadata (labels, page IDs, pair IDs)

To re-download: `python scripts/01_inspect_cga.py --download`

## Processed data

| File | Step | Description |
|------|------|-------------|
| `ordering_quality.csv` | 2A | Per-conversation ordering assessment (RELIABLE/QUESTIONABLE) |
| `cga_clean.csv` | 2B | 3,342 reliably ordered conversations, 20,850 turns |
| `cga_scored.csv` | 6 | + sentiment polarity and anger intensity scores |
| `cga_extended_scores.csv` | 12 | + toxicity and 7 Hartmann emotion scores |
| `cga_volatility.csv` | 7 | 4 metrics × 2 signals per conversation |
| `cga_extended_volatility.csv` | 13 | 7 metrics × 9 signals per conversation |
| `human_annotations.csv` | — | 98 human-annotated turns for model validation |

## Dataset composition

- **4,188** raw conversations → **3,342** after filtering for reliable turn ordering (846 excluded)
- **1,665** stable + **1,677** derailed (balanced)
- **20,850** total turns, **20,677** scored (173 empty)
- **1,701** Wikipedia page clusters
