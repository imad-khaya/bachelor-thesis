### 6. Anger model behavior

In the initial functionality test, the anger-intensity model produced scores around 0.35 even for neutral/low-anger examples, while clearly angry examples produced higher scores around 0.78–0.80. Therefore, the raw score should not be interpreted as a probability of anger or assumed to be perfectly calibrated to an absolute anger level.

The thesis primarily uses these scores to construct turn-level anger trajectories and measure changes across conversational turns. The model's behavior on actual CGA comments should be inspected before the full analysis.

### 7. Sarcasm misclassification in CGA sample

In the Step 5 sample, conversation 154234379 turn 5 ("COOL! Present me the line!!!!!!!!!!") scored polarity +0.962 despite being sarcastic. The sentiment model classifies surface-level lexical cues (exclamation, "COOL") as positive. This is a known limitation of pretrained sentiment models without sarcasm-awareness. It may affect polarity trajectories in conversations containing sarcasm, but does not warrant switching models or adding sarcasm detection for this thesis.

### 8. Extremely long CGA turns

One turn in the sample (conversation 172496084, turn 9) contained 140,256 characters. Truncation to 512 tokens means the model only sees the beginning of such turns. The original text is preserved. This is an edge case; most turns are well within the token limit.

### 9. Preliminary volatility definitions require clarification

During preparation of the 100-conversation prototype, the thesis PDF (page 7,
Sections 1.8–1.9) was checked. It names the four volatility measures but does not
specify the standard-deviation denominator or an exact maximum-shift formula.
Step 5 excludes empty turns from scoring, but does not determine whether sequential
changes should bridge the resulting gaps. These choices can affect measured
volatility. Together with the already-open attack-turn inclusion question, they
require explicit decisions before this experiment runs. Proposals and the pending
status were recorded in `preliminary_results.md` before execution.

Resolved for the preliminary prototype only: the user approved including attack
turns, population SD (divide by n), maximum absolute consecutive shift, and
omitting empty turns from trajectories while bridging the gaps. Any conversation
with fewer than two scored turns must stop the experiment. These approvals do
not resolve or change the main thesis methodology.

### 10. Preliminary full-conversation volatility comparison

In the seed-42 prototype sample of 50 stable and 50 derailed conversations,
derailed conversations had higher means and medians for all four approved
volatility measures in both sentiment and anger. The distributions overlap.
These are descriptive findings only; no statistical tests or predictive evaluation
were performed. Including attack turns means the results describe conversations
including the derailment event and cannot establish advance warning of an attack.
See `preliminary_results.md` for the results and separate output files.

The run scored 629 of 635 turns, omitting 6 empty turns from trajectories and
truncating 7 inputs. Empty-turn omission created 5 consecutive-score pairs that
bridge gaps in original turn numbers. Scored conversation lengths vary (3–11
stable; 3–10 derailed), which may affect measures such as range and maximum shift.
No length adjustment or methodological change was applied.

### 11. Full-dataset scoring coverage and truncation

Step 6 retained all 20,850 comments in 3,342 conversations. There are 173 empty
or whitespace-only comments with no scores, and 332 non-empty comments required
input truncation to 512 tokens. The full original text is preserved, but those
332 scores describe only the beginning of the comments. This extends the
truncation limitation observed in the sample to the full cleaned dataset.
All 20,677 non-empty comments received finite sentiment and anger scores.
No raw anger outputs fell outside the intended 0-1 scale; this does not establish
that the scores are calibrated or that the model interpreted every comment correctly.
No new preprocessing or volatility decisions were made. See `step_6_full_scoring.md`.

### 12. Full-dataset trajectories bridge missing-score gaps

Step 7 used 20,677 scored turns across all 3,342 conversations. Omitting the 173
empty/unscored turns created 134 consecutive-score pairs spanning gaps in original
turn numbers. These changes are between consecutive available scores, not always
adjacent original comments. No missing scores were interpolated. Every conversation
had at least two scored turns, so no conversation required exclusion or a new rule.

For Step 7, the user explicitly approved the full-dataset methodology: include
attack turns, preserve turn order, omit unscored turns and bridge gaps, use population
SD, range, mean absolute consecutive change and maximum absolute consecutive change,
and stop if fewer than two scored turns remain. This extends the previously
prototype-only decisions to this requested full-dataset calculation. It does not
authorize statistical comparisons or establish pre-attack predictive performance.

### 13. Full-dataset descriptive differences (Step 8A)

Across 1,665 stable and 1,677 derailed conversations, derailed conversations have
higher means and medians in all eight volatility measurements. The Q1-to-Q3
intervals overlap between groups in every measurement. Group population SD is
lower for derailed conversations in all four sentiment measures, but higher in
all four anger measures; average volatility and spread across conversations are
different properties.

These findings describe the full cleaned dataset with attack turns included.
They do not establish significance, causation, predictive performance, or which
measure is best. No tests or effect sizes were calculated or selected. Population
SD for group summaries, inclusive quartiles, and ECDF plots were explicitly
approved for Step 8A. See `step_8a_descriptive_comparison.md` for exact values.

### 14. Pair and page dependence affects Step 8B inference

The focused metadata review found 1,394 disjoint, reciprocal complete pairs,
each with one stable and one derailed conversation from the same page and round.
The 554 unmatched retained conversations (271 stable; 283 derailed) all have raw
partners that were classified QUESTIONABLE by Step 2A. Thus, pair loss is explained
by the earlier ordering filter; random loss is not established.

The retained conversations span 1,701 pages; 1,253 pages contain multiple
conversations. Complete pairs occupy 1,246 pages, including 97 pages with multiple
pairs. Pair-level analysis alone would not remove all page-level dependence.
Page-clustered inference is proposed, not implemented or approved. Cross-page
speaker dependence was not examined. See `step_8b_dependence_review.md` for counts,
options, tradeoffs, and the pending methodology approval.

### 15. Approved Step 8B statistical evaluation

Following explicit user approval, all 3,342 conversations were retained for
equal-weighted mean comparisons with page-clustered standard errors across
1,701 pages. All eight derailed-minus-stable mean differences are positive and
meet alpha=0.05 after Holm correction. Sentiment mean absolute change is closest
to the threshold (adjusted p=0.0455024). These results concern mean differences
under the approved assumptions, not causation or practical importance.

Anger range has the highest observed pooled AUC (0.793785), with unpaired
rank-biserial correlation 0.587570. The two are equivalent descriptions of rank
separation because rank-biserial equals 2*AUC-1. No comparison between AUCs was
tested, so this does not establish statistical superiority or generalization.
Attack turns remain included; this is not evidence of pre-attack prediction.
Between-page independence remains an assumption, and clustering does not adjust
for topic, conversation length or nonrandom filtering. All independent checks
passed. See `step_8b_statistical_evaluation.md`. This approval and implementation
supersede the pending status recorded in observation 14.

### 16. Interpretation distinguishes variation, escalation and discrimination

Step 9 interprets the completed results without new analyses. SD and range
describe overall score variation; they do not retain the order of changes.
Absolute consecutive changes retain adjacency but not direction. Thus, the
highest observed AUC for anger range does not establish a pattern of gradual
escalation. Sentiment mean absolute change is significant after Holm adjustment
(p=0.0455024), while its observed AUC is 0.523180: significance of a mean
difference does not establish useful discrimination. Explanations involving
anger's relation to attacks remain interpretations, not tested mechanisms.
See `step_9_interpretation.md` for the three research-question answers and limits.

## Open points to revisit

- ~~Decide how empty and whitespace-only CGA comments should be handled before emotion inference.~~ Resolved: exclude from scoring, flag as `is_empty`.
- ~~Decide whether the main volatility analysis should include the personal-attack turn or focus on pre-derailment turns.~~ Resolved for Step 7: the user approved including all turns, including attacks, in full-dataset volatility calculations.
- Consider whether a second sentiment model should later be used as a robustness check.
