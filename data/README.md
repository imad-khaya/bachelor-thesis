# CGA-WIKI raw data

Downloaded 2026-09-27 from the official Cornell ConvoKit distribution, with both annotation rounds (2018 and 2019). No processed dataset has been created. All raw files, text, labels, and `annotation_year` values are preserved.

Sources:

- Dataset documentation: https://convokit.cornell.edu/documentation/awry.html
- Official download registry: https://raw.githubusercontent.com/CornellNLP/ConvoKit/master/download_config.json
- Archive: https://zissou.infosci.cornell.edu/convokit/datasets/conversations-gone-awry-corpus/conversations-gone-awry-corpus.zip

The registry uses HTTP; the download uses HTTPS on the same Cornell host and path. The registry's `cur_version` is 4, while the downloaded `index.json` has `version: 6`; these are the values supplied by the publisher. The archive SHA-256 identifies the exact bytes used:

```text
84e2d1ac60a3269251b5e175e549fc65cec875fdc926f99172b5b70d3ca1b122
```

## Files

The archive is retained at `raw/conversations-gone-awry-corpus.zip`. Its contents are in `raw/conversations-gone-awry-corpus/`:

| File | Content | Needed for the next data-handling step? |
| --- | --- | --- |
| `utterances.jsonl` | One JSON object per utterance, including section headers | Yes |
| `conversations.json` | Dictionary keyed by conversation ID, with labels and metadata | Yes |
| `speakers.json` | 8,069 speaker IDs mapped to empty metadata dictionaries | Optional; utterances already contain speaker IDs |
| `corpus.json` | Empty corpus metadata object | No |
| `index.json` | Metadata type declarations and corpus version | Reference only |
| `info.parsed.jsonl` | Existing parse metadata sidecar with `id` and `value` | No |
| `vect_info.prompt_types__prompt_dists.6.keys` | IDs associated with the supplied vector array | No |
| `vect_info.prompt_types__prompt_dists.6.npy` | Existing prompt-type vector array | No |

The supplied parses, vectors, and `toxicity` values were downloaded as part of the archive; no models were run and none of these fields was used as an emotion score.

## Fields to retain for Step 2

From `utterances.jsonl`:

- `id`: unique utterance ID (string).
- `conversation_id`: join key into `conversations.json` (string).
- `text`: original text, including existing corpus markup and placeholders.
- `speaker`: speaker identifier.
- `timestamp`: Unix seconds (numeric); for chronological inspection.
- `reply-to`: parent utterance ID or null. This is the literal raw key, although the documentation calls it `reply_to`.
- `meta.is_section_header`: distinguishes titles from comments.
- `meta.comment_has_personal_attack`: supplied comment-level boolean annotation.

Other available utterance metadata: `meta.toxicity` and `meta.parsed`; neither is needed for the planned sentiment/anger extraction.

From `conversations.json`, retain the dictionary key as the conversation ID and all eight metadata fields:

- `conversation_has_personal_attack`: boolean outcome; false = stable, true = derailed.
- `annotation_year`: string `2018` or `2019`, preserved for round identification.
- `pair_id`: matched conversation ID.
- `split`: supplied train/val/test assignment.
- `verified`, `pair_verified`: annotation-validation flags, not outcome labels.
- `page_id`, `page_title`: source page identifiers/context.

The core join uses `utterances.conversation_id` and the conversation dictionary key. Do not infer outcomes from toxicity or the validation flags. Both rounds and all quality-flag values are included here.

## Reproduce the inspection

Requires Python 3.11+; no third-party packages. From the project root:

```powershell
python scripts/inspect_cga.py --download
```

The script reuses the archive if present. To inspect locally without extracting/downloading again:

```powershell
python scripts/inspect_cga.py
```

The report is saved by default to `.docs/step_1_cga_inspection.md`. Every project step must have a Markdown report in `.docs`.

`load()` returns the original conversation dictionary and utterance list, including all metadata. The report contains counts, length summaries, structural checks, and four complete example conversations sorted by timestamp. Example selection avoids timestamp ties; no tie-breaking policy or conversation reconstruction has been implemented.

## Ordering observations for a later decision

Raw file order is not consistently chronological. Timestamps tie in many conversations, and some replies precede their parent by timestamp. Some parent/root records are absent and some reply links point to the utterance itself. Consequently, timestamp sorting alone does not establish a unique, fully consistent conversational sequence, and reply links cannot simply be assumed to form valid trees. The inspection reports these conditions without repairing them. A preprocessing/ordering policy, and any decision about including the attack turn, remains for a later explicitly requested step.

Section headers are counted separately for descriptive inspection, not removed from stored or loaded records. The official documentation says to ignore them in NLP tasks; no NLP task is performed in Step 1.
