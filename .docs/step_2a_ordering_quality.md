# Step 2A: Conversation ordering quality

## Scope and classification rule

Only actual comments are assessed. Section headers remain in the raw files and are consulted solely to recognize reply targets that are known headers. No conversation is modified, removed, or exported as preprocessed data.

Timestamps are the primary signal. For each group of comments sharing one timestamp, directed parent-to-reply edges must imply a unique topological order: at every removal step exactly one node may have no remaining predecessor. Choosing an arbitrary ID or file-order tie-break is not allowed. A cycle is inconsistent; multiple valid orders are ambiguous. Replies to earlier timestamps do not distinguish siblings at the same timestamp.

RELIABLE means all timestamps are valid, every tie has a unique reply-implied order, and no comment-level relationship is missing, self-referential, cross-conversation, or timestamp-inverted. Otherwise the conversation is QUESTIONABLE. Null parents and links to known headers in the same conversation are accepted. A missing conversation root is not separately penalized unless a comment references that missing record.

This is a conservative operational definition, not independent verification of historical chronology. In particular, an absent reply target is treated as questionable even if the remaining timestamps are distinct. No attack labels, emotion scores, or verification flags are used to decide ordering quality.

## Counts

| Classification | Stable | Derailed | Total |
| --- | ---: | ---: | ---: |
| RELIABLE | 1,665 | 1,677 | 3,342 |
| QUESTIONABLE | 429 | 417 | 846 |

Total: 4,188 conversations, 26,188 comments. 3,833 header records excluded from assessment.

## Questionable reasons

Counts are conversations with each reason; reasons overlap.

| Reason | Conversations |
| --- | ---: |
| missing_reply_target | 588 |
| ambiguous_tie | 249 |
| self_reply | 78 |
| reply_before_parent | 0 |
| cyclic_tie | 0 |
| cross_conversation_reply | 0 |
| invalid_timestamp | 0 |
| no_comments | 0 |

Unlike Step 1, these checks exclude headers: there are no timestamp inversions between an actual comment and its actual comment parent. Header-related timestamps and links explain why the earlier all-record inspection reported more ordering problems. Missing-target counts here count affected conversations, not individual links.

## Timestamp ties

A tie group is two or more comments in one conversation with exactly the same timestamp. Counts below are groups, not pairs. A locally resolved tie can occur in an otherwise questionable conversation.

| Tie outcome | Tie groups | Comments in those groups |
| --- | ---: | ---: |
| unique | 4 | 8 |
| ambiguous | 279 | 654 |
| cyclic | 0 | 0 |

Conversations with ties: 253; with all ties resolved locally: 4; with at least one unresolved tie: 249.

Accepted comment-to-header links: 8,597. Header timestamps and header reply links do not affect classification.

## Five example questionable conversations

Examples are selected to cover different reasons where possible, choosing the shortest available conversation for each reason. Tables show every actual comment. Rows use timestamp order with ID only as a display tie-break; this does not resolve ties or define an analysis order. Times are Unix seconds.

### 113715557.51604.51604

Round: 2019; outcome: stable. Reasons: ambiguous_tie.

| Comment ID | Timestamp | Reply target |
| --- | ---: | --- |
| 113715557.51632.51604 | 1173401342.0 | 113715557.51604.51604 |
| 113814500.52127.54109 | 1173442062.0 | 113715557.51604.51604 |
| 113814500.53803.54109 | 1173442062.0 | 113715557.51604.51604 |
| 115935052.55403.55403 | 1174186971.0 | 113715557.51604.51604 |
| 124522691.61226.61226 | 1177123973.0 | 115935052.55403.55403 |

- ambiguous tie at 1173442062.0: 113814500.52127.54109, 113814500.53803.54109

### 111603073.8923.8923

Round: 2018; outcome: stable. Reasons: missing_reply_target.

| Comment ID | Timestamp | Reply target |
| --- | ---: | --- |
| 111603073.9156.8923 | 1172680288.0 | 111603073.8923.8923 |
| 111611194.9267.9267 | 1172682617.0 | 111603073.9156.8923 |
| 111612634.9373.9373 | 1172683042.0 | 111611408.9267.9267 |

- missing_reply_target: 111612634.9373.9373 (timestamp=1172683042.0) -> parent 111611408.9267.9267 (absent from raw corpus)

### 103713917.1219.1219

Round: 2018; outcome: derailed. Reasons: self_reply.

| Comment ID | Timestamp | Reply target |
| --- | ---: | --- |
| 103714647.1409.1409 | 1169942206.0 | 103714647.1409.1409 |
| 103842721.2844.2844 | 1169995910.0 | 103714647.1409.1409 |
| 103918995.2951.2947 | 1170018888.0 | 103714647.1409.1409 |

- self_reply: 103714647.1409.1409 (timestamp=1169942206.0) -> parent 103714647.1409.1409 (timestamp=1169942206.0)

### 131070217.503793.503793

Round: 2019; outcome: derailed. Reasons: ambiguous_tie.

| Comment ID | Timestamp | Reply target |
| --- | ---: | --- |
| 131070217.503833.503793 | 1179248804.0 | 131070217.503793.503793 |
| 131078082.507259.507259 | 1179250593.0 | 131070217.503793.503793 |
| 131082857.503833.503793 | 1179251671.0 | 131070217.503793.503793 |
| 131082857.507838.503793 | 1179251671.0 | 131078082.507259.507259 |
| 131086178.508779.508779 | 1179252424.0 | 131082857.507838.503793 |

- ambiguous tie at 1179251671.0: 131082857.503833.503793, 131082857.507838.503793

### 115857386.6977.6977

Round: 2018; outcome: stable. Reasons: missing_reply_target.

| Comment ID | Timestamp | Reply target |
| --- | ---: | --- |
| 115857386.7013.6977 | 1174162465.0 | 115857386.6977.6977 |
| 115911696.7257.7257 | 1174179104.0 | 115857386.7013.6977 |
| 143688858.5870.5870 | 1184057992.0 | 115911764.7257.7257 |

- missing_reply_target: 143688858.5870.5870 (timestamp=1184057992.0) -> parent 115911764.7257.7257 (absent from raw corpus)

## Recommendation (not applied)

For a simple prototype, retain only conversations classified RELIABLE under this rule and exclude QUESTIONABLE conversations as whole conversations. Within retained conversations, use ascending timestamps and the unique reply-implied order within ties. Do not repair links or invent a tie-break. This would be a conservative subset, not the full CGA-WIKI population; report the retained label and annotation-round composition when applying the rule. No exclusion has been applied here.

## Artifacts and validation

- Script: `scripts/assess_cga_ordering.py` (Python standard library).
- Per-conversation assessment: `.docs/step_2a_ordering_quality.csv`; retains annotation_year and supplied outcome labels. This is an audit table, not a processed conversation dataset.
- Reproduce: `python scripts/assess_cga_ordering.py`.
- SHA-256 hashes of all eight extracted raw files matched before and after assessment.

## Short summary

We checked the order of actual comments in all 4,188 CGA-WIKI conversations, ignoring section headings. Under the stated conservative checks, 3,342 conversations have a reconstructable order and 846 have ambiguous or inconsistent ordering.

Reply links resolved 4 groups of tied timestamps. Another 279 tie groups remained unresolved. The observed problems are missing reply targets, ambiguous ties and self-replies. No comment-to-comment timestamp inversions were found after ignoring headers.

For the later prototype, we recommend using only the reliable group and documenting the resulting subset. That rule has not been applied: all original conversations and files remain unchanged. No emotion models, volatility calculations or preprocessing were run.
