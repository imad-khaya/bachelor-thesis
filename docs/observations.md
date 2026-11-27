# Methodological observations

Research observations, model caveats, and analytical decisions recorded during the pipeline development. Each observation documents a finding or decision point without changing the methodology.

### 1. Anger model behavior

The anger-intensity model produces scores around 0.35 even for neutral/low-anger examples, while clearly angry examples score around 0.78–0.80. The raw score should not be interpreted as a probability of anger. The thesis uses these scores to construct trajectories and measure changes across turns.

### 2. Sarcasm misclassification

In the Step 5 sample, conversation 154234379 turn 5 ("COOL! Present me the line!!!!!!!!!!") scored polarity +0.962 despite being sarcastic. The sentiment model classifies surface-level cues as positive. This is a known limitation of pretrained sentiment models. It may affect polarity trajectories but does not warrant switching models for this thesis.

### 3. Extremely long CGA turns

One turn (conversation 172496084, turn 9) contained 140,256 characters. Truncation to 512 tokens means the model only sees the beginning. The original text is preserved. Most turns are well within the token limit.

### 4. Volatility definitions

The thesis names four volatility measures but the exact formulas required clarification. The approved definitions: population SD (divide by n), range, mean absolute consecutive change, and maximum absolute consecutive shift. Empty turns are omitted from trajectories while bridging the gaps. Any conversation with fewer than two scored turns stops the pipeline.

### 5. Full-dataset scoring coverage

Step 6 retained all 20,850 comments. 173 are empty (no scores), 332 required truncation to 512 tokens. All 20,677 non-empty comments received finite scores. No raw anger outputs fell outside the intended 0-1 scale, though this does not establish calibration.

### 6. Trajectory gap bridging

Step 7 used 20,677 scored turns. Omitting 173 empty turns created 134 consecutive-score pairs spanning gaps in original turn numbers. These changes measure adjacent available scores, not always adjacent original comments. No interpolation was applied.

### 7. Descriptive differences (Step 8A)

Derailed conversations have higher means and medians in all 8 volatility measurements. Q1-to-Q3 intervals overlap in every measurement. These are descriptive findings with attack turns included — they do not establish significance or predictive performance.

### 8. Pair and page dependence (Step 8B)

1,394 complete pairs (one stable, one derailed from the same page and round). 554 unmatched conversations have raw partners classified QUESTIONABLE by Step 2A. 1,701 pages total, 1,253 with multiple conversations. Page-clustered inference was adopted to handle within-page dependence. Cross-page speaker dependence was not examined.

### 9. Statistical evaluation results

All 8 mean differences are positive and significant after Holm correction (alpha=0.05). Sentiment mean absolute change is closest to the threshold (adjusted p=0.0455). Anger range has the highest AUC (0.794). These results include attack turns and do not establish pre-attack prediction or causation.

### 10. Interpretation notes

SD and range describe overall score variation without retaining temporal order. Consecutive changes retain adjacency but not direction. The highest AUC for anger range does not establish gradual escalation. Significance of a mean difference does not establish useful discrimination (sentiment MAC: significant but AUC=0.523).
