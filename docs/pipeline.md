# Analysis Pipeline Summary

Each step corresponds to a numbered script in `scripts/`. All processed data and results are pre-computed in the repository.

## Step 1: Dataset inspection (`01_inspect_cga.py`)
Downloaded the CGA-WIKI corpus: 4,188 conversations (2,094 stable, 2,094 derailed) from both annotation rounds (2018, 2019). Identified ordering issues: tied timestamps, missing reply targets, and inconsistent reply links in some conversations.

## Step 2A–2B: Data cleaning (`02a_assess_ordering.py`, `02b_create_clean.py`)
Classified each conversation's turn ordering as RELIABLE or QUESTIONABLE based on timestamps and reply-link consistency. Retained 3,342 conversations (1,665 stable, 1,677 derailed) with unambiguous ordering. Exported to `cga_clean.csv` with 20,850 turns. Original text preserved exactly; section headers removed.

## Steps 3–4: Model validation (`03_test_sentiment.py`, `04_test_anger.py`)
Tested the sentiment model (Cardiff RoBERTa) on 8 hand-written sentences and the anger model (Baber RoBERTa) on 6 sentences. Verified correct label mappings, finite outputs, and expected score ranges. Anger baseline is ~0.35 for neutral text (not calibrated to zero).

## Step 5: Sample scoring (`05_score_sample.py`)
Scored a 20-conversation sample (10 per label, seed=42) to validate the scoring pipeline before full-dataset inference. This module is also imported by Step 6 for its `score_turns()` function.

## Step 6: Full scoring (`06_score_full.py`)
Scored all 20,850 turns with sentiment (softmax → polarity = P(pos) − P(neg)) and anger (raw regression). 20,677 scored, 173 empty (blank scores, `is_empty=True`), 332 truncated to 512 tokens. CPU inference, ~2 hours.

## Step 7: Volatility computation (`07_compute_volatility.py`)
Computed 4 metrics per signal (sentiment, anger) per conversation: population SD, range, mean absolute change, maximum shift. Empty turns bridged (134 gaps). All 3,342 conversations have ≥2 scored turns. Output: `cga_volatility.csv`.

## Step 8A: Descriptive statistics (`08a_descriptive_stats.py`)
Group summaries (mean, median, quartiles) and ECDF plots. Derailed conversations have higher means in all 8 measures. Distributions overlap. No statistical tests.

## Step 8B: Statistical evaluation (`08b_dependence_review.py`, `08b_statistical_evaluation.py`)
Metadata review identified 1,701 Wikipedia page clusters. Page-clustered OLS (CRV1 sandwich SEs, Holm correction, alpha=0.05): all 8 mean differences significant. Best AUC: anger range = 0.794. ROC AUC computed via rank method with half-credit ties.

## Step 10: Length analysis (`10_length_analysis.py`)
Derailed conversations average 0.54 more scored turns (significant). Added `n_scored_turns` as OLS covariate: all 8 adjusted differences remain significant. Residual AUCs slightly lower than unadjusted.

## Step 11: Pre-attack analysis (`11_pre_attack_analysis.py`)
Removed the last turn (attack turn) from each derailed conversation. Attack turn carries max anger in 72.6% of derailed conversations. After trimming: 7/8 significant without length control, 6/8 with length control. Best pre-attack AUC: anger MAC = 0.577.

## Step 12: Extended scoring (`12_score_extended.py`)
Added two models: toxicity (Unitary, sigmoid) and Hartmann 7-emotion classifier (softmax over Ekman emotions). Output: `cga_extended_scores.csv` with 9 total signals. ~3 hours CPU.

## Step 13: Extended volatility (`13_compute_extended_volatility.py`)
Computed 7 metrics (added MSSD, AR(1), slope) for all 9 signals = 63 measures (54 testable, 9 NaN AR(1)). Output: `cga_extended_volatility.csv`.

## Step 14: Full evaluation (`14_evaluate_extended.py`)
Ran all four analysis conditions on 54 testable measures. Progressive attenuation: 34 → 33 → 30 → 27 significant. Toxicity near-perfect full-conversation (AUC 0.98) but circular (attack turn is toxic by definition). Best pre-attack: Hartmann P(anger) MAC = 0.5955. Anger model validation: Baber–Hartmann Pearson r = 0.54. See `key_findings.md` for detailed results.

## Human annotation (`human_annotation.py`)
98 turns rated by a single annotator for sentiment (-2 to +2) and anger (0-3). Spearman correlations: sentiment ρ = 0.617, Baber anger ρ = 0.475, Hartmann anger ρ = 0.221.

## Figures (`fig1–fig4_*.py`)
- Fig 1: Example anger trajectories (stable vs derailed)
- Fig 2: Best AUC per signal (full vs pre-attack)
- Fig 3: Attack-turn dominance by signal
- Fig 4: AUC heatmap (full vs pre-attack, all signal–metric combinations)
- Fig 5: Mean AUC by metric category (generated separately)
