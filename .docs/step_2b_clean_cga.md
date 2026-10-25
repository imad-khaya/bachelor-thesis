# Step 2B: Clean CGA prototype dataset

## Scope and output

Created `data/processed/cga_clean.csv` using exactly the RELIABLE conversation IDs from `.docs/step_2a_ordering_quality.csv`. Section-header records were omitted. All other comments in those conversations were retained, including personal-attack comments. No text cleaning was performed.

## Counts

| Measure | Count |
| --- | ---: |
| Conversations | 3,342 |
| Comments | 20,850 |
| Stable conversations | 1,665 |
| Derailed conversations | 1,677 |
| Missing/null text values | 0 |
| Empty strings | 135 |
| Nonempty whitespace-only strings | 38 |

| Annotation round | Stable | Derailed |
| --- | ---: | ---: |
| 2018 | 391 | 375 |
| 2019 | 1,274 | 1,302 |

## Fields

| CSV column | Meaning |
| --- | --- |
| conversation_id | Original conversation identifier |
| utterance_id | Original utterance id |
| turn_number | Sequential integer starting at 1 within each conversation |
| timestamp | Original numeric Unix timestamp |
| text | Exact original comment string |
| annotation_year | Original 2018/2019 annotation round |
| label | stable if conversation_has_personal_attack is false; derailed if true |
| comment_has_personal_attack | Original boolean annotation, serialized as True/False |

## Ordering and text preservation

Comments use ascending timestamps. Within equal timestamps, the unique parent-before-reply order approved in Step 2A is materialized. No file-position or ID tie-break is used. Conversation blocks are listed by conversation ID; this does not affect within-conversation ordering.

Text is copied directly from the source JSON string, including case, punctuation, URLs, markup, leading/trailing whitespace and embedded newlines. CSV quoting is serialization only: UTF-8 and Python csv with newline="" preserve the original values on read-back. No additional conversation or comment filters were applied.

## Validation and reproduction

- Rechecked that all selected conversations satisfy the unchanged Step 2A assessment.
- Verified all 3,342 selected IDs, per-conversation comment counts, labels and annotation years against Step 2A.
- Read the saved CSV back and compared every field, including every text string, against the intended source values.
- Some text exceeds Python csv's default 131,072-character field limit. The script increases the reader limit to the longest retained text; no truncation is performed. Other Python csv consumers must also increase their reader limit (for example, csv.field_size_limit(10_000_000)).
- Verified exact comment-ID membership, no duplicate comments, contiguous turn numbers, nondecreasing timestamps and parent-before-reply order for retained comment links.
- SHA-256 hashes of all eight extracted original CGA files matched before and after export.
- Reproduce with `python scripts/create_clean_cga.py` (Python standard library only).

## Short summary

The prototype CSV is ready. It contains 3,342 reliably ordered conversations and 20,850 comments: 1,665 conversations are stable and 1,677 are derailed. Both annotation rounds are retained.

Section headings were removed, comments were ordered using the Step 2A rules, and turns were numbered from 1 in each conversation. Comment text is unchanged. There are no missing/null text values; 135 empty strings and 38 whitespace-only strings were found.

The original CGA files remain unchanged. No emotion models or volatility calculations were run.
