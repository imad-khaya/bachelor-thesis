# Step 14: Key Findings

## Overview
- 9 signals x 7 metrics = 63 measures (54 testable, 9 skipped due to NaN AR(1))
- 3,342 conversations (1,665 stable, 1,677 derailed), 1,701 page clusters

## Progressive Attenuation
| Condition | Significant / Testable |
|---|---|
| Full conversation | 34 / 54 |
| Length-adjusted | 33 / 54 |
| Pre-attack (no length) | 30 / 54 |
| Pre-attack + length | 27 / 54 |

## Attack-Turn Dominance (% of derailed where attack turn carries max score)
| Signal | % |
|---|---|
| toxicity | 96.6% |
| anger (Baber) | 72.6% |
| emo_anger (Hartmann) | 56.9% |
| emo_disgust | 46.7% |
| emo_sadness | 18.1% |
| emo_fear | 17.6% |
| emo_surprise | 15.3% |
| emo_joy | 11.0% |
| sentiment | 1.7% |

## Best AUCs
### Full conversation
- toxicity_range: 0.9765
- toxicity_slope: 0.9765
- toxicity_maximum_shift: 0.9762
- toxicity_population_sd: 0.9747
- anger_slope: 0.8075
- anger_range: 0.7938

### Pre-attack (best per signal)
- emo_anger mean_absolute_change: 0.5955 (Cohen's d = 0.294)
- anger mean_absolute_change: 0.5771 (d = 0.274)
- toxicity mean_absolute_change: 0.5665 (d = 0.167)
- emo_disgust mean_absolute_change: 0.5608 (d = 0.180)
- emo_fear slope: 0.5107 (d = 0.053) — near chance
- emo_surprise slope: 0.5062 (d = 0.001) — chance
- sentiment mean_absolute_change: 0.4898 (d = -0.012) — REVERSED
- emo_sadness slope: 0.4909 (d = 0.019) — chance
- emo_joy slope: 0.4579 (d = -0.098) — REVERSED (stable more volatile)

## Signal Reversals (full positive beta -> pre-attack negative beta)
11 combinations reverse direction. Major reversals:
- ALL 5 sentiment metrics reverse
- emo_anger slope reverses (attack drove upward trend)
- emo_fear range/SD/max-shift reverse
- emo_joy is below 0.5 in both conditions (stable always more joy-volatile)

## Metric Category Findings
- **Instability (mean_abs_change, MSSD)**: best pre-attack performance across signals. Less dominated by single extreme turns.
- **Variability (SD, range)**: most inflated by attack turn. Largest full-to-pre-attack AUC drops.
- **Direction (slope)**: anger slope has highest full AUC (0.8075) but drops to 0.5662 pre-attack. Slope captured "anger rises" = the attack.
- **Inertia (AR(1))**: 9 measures skipped (NaN). Where available, not a strong discriminator.

## Anger Model Validation
- N = 20,677 scored turns
- Pearson r = 0.5398
- Spearman rho = 0.5280
- Moderate correlation: models agree on direction but not magnitude
- Both anger signals are top-2 pre-attack predictors despite only moderate correlation — strengthens the anger finding

## MSSD Decomposition (Bos et al. 2019)

MSSD = 2 * SD^2 * (1 - AR(1))

### Full conversation
| Signal | Stable SD | Derailed SD | Stable AR(1) | Derailed AR(1) | Stable MSSD | Derailed MSSD |
|---|---|---|---|---|---|---|
| anger | 0.0463 | 0.0736 | -0.1596 | -0.0857 | 0.005954 | 0.012179 |
| emo_anger | 0.0803 | 0.1581 | -0.2096 | -0.1093 | 0.029807 | 0.064026 |
| toxicity | 0.0165 | 0.2914 | -0.1879 | -0.0128 | 0.006837 | 0.154597 |
| sentiment | 0.3144 | 0.3386 | -0.1899 | -0.1498 | 0.280773 | 0.294961 |

Key insight: AR(1) is NEGATIVE for both groups across all signals (~-0.1 to -0.25).
This means anti-persistence: emotions swing back and forth. Expected in multi-speaker conversations.
Derailed has HIGHER AR(1) (less anti-persistent) but this is overshadowed by the SD increase.
Higher MSSD in derailed is driven by amplitude (SD), not oscillation frequency.

### Pre-attack
| Signal | Stable SD | Derailed SD | Stable AR(1) | Derailed AR(1) |
|---|---|---|---|---|
| anger | 0.0463 | 0.0514 | -0.1596 | -0.1975 |
| emo_anger | 0.0803 | 0.1018 | -0.2096 | -0.1996 |
| toxicity | 0.0165 | 0.0258 | -0.1879 | -0.1892 |
| sentiment | 0.3144 | 0.3046 | -0.1899 | -0.2429 |
| emo_joy | 0.0557 | 0.0356 | -0.1792 | -0.2080 |

Pre-attack: anger SD difference shrinks from +0.027 to +0.005, toxicity from +0.275 to +0.009.
Sentiment and joy REVERSE: stable has higher SD pre-attack.
Pre-attack derailed conversations are MORE anti-persistent in sentiment (AR(1) -0.24 vs -0.19).

## Pre-Attack Mean Levels (not variation)
| Signal | Stable mean | Derailed mean | Diff |
|---|---|---|---|
| anger | 0.4179 | 0.4411 | +0.023 |
| toxicity | 0.0095 | 0.0157 | +0.006 |
| sentiment | -0.1932 | -0.3096 | -0.116 |
| emo_anger | 0.0858 | 0.1139 | +0.028 |
| emo_joy | 0.0394 | 0.0243 | -0.015 |
| emo_disgust | 0.0881 | 0.1062 | +0.018 |

Pre-attack derailed conversations are more negative in sentiment (-0.31 vs -0.19),
slightly angrier, slightly more toxic, and have less joy. But these are LEVEL differences,
not VARIABILITY differences. The variability story is different from the level story.

## Turn-Level Signal Correlations
|  | anger | toxicity | emo_anger | emo_disgust | emo_joy | sentiment |
|---|---|---|---|---|---|---|
| anger | 1.000 | 0.469 | 0.540 | 0.338 | -0.210 | -0.686 |
| toxicity | 0.469 | 1.000 | 0.424 | 0.311 | -0.039 | -0.326 |
| emo_anger | 0.540 | 1.000 | 1.000 | 0.256 | -0.102 | -0.375 |
| sentiment | -0.686 | -0.326 | -0.375 | -0.377 | 0.370 | 1.000 |

- Anger (Baber) and sentiment are the most correlated pair (r = -0.69, strong negative)
- Anger (Baber) and emo_anger (Hartmann) correlate at r = 0.54 (moderate, as noted in validation)
- Toxicity correlates moderately with anger signals (~0.42-0.47)
- Joy is weakly anti-correlated with anger (-0.21) and positively with sentiment (0.37)

## Key Narrative Points
1. Toxicity is near-perfect full-conversation (AUC 0.98) but the attack turn IS toxic by definition (96.6%) — this is circular
2. Pre-attack: only anger-related instability retains a small signal (best AUC 0.5955, Cohen's d 0.29 = small effect)
3. Instability measures > variability measures for pre-attack detection
4. Joy and sentiment volatility REVERSE pre-attack — stable conversations are more emotionally varied before attacks
5. The metric × signal × scope interaction is the central thesis finding
6. MSSD decomposition: full-conversation instability comes from amplitude (SD), not oscillation rate; attack turn inflates SD
7. All signals show negative AR(1) (anti-persistence) — multi-speaker conversations naturally oscillate
8. Pre-attack LEVEL differences exist (derailed is more negative/angry) but are smaller than variability differences in the full analysis
9. Anger (Baber) and sentiment are strongly anti-correlated (r = -0.69) — they capture opposite poles of the same dimension
10. Two independent anger models (r = 0.54) both identify anger instability as the best pre-attack signal — this is the strongest validation of the anger finding

## Full vs Pre-Attack AUC Changes
- 50 of 54 measures have LOWER AUC pre-attack (attack inflates them)
- 4 measures IMPROVE pre-attack — all slopes: emo_fear, emo_surprise, emo_joy, sentiment
  - sentiment_slope: 0.2523 -> 0.4273 (biggest gain) — attack turn pulled slope down massively
  - These slopes were distorted by the attack turn in the OPPOSITE direction
- Biggest drops: all 6 toxicity measures (drop 0.39-0.44), then anger range/slope (drop 0.24)

## Sentiment Slope Observation
- Full conversation: sentiment_slope AUC = 0.2523, Cohen's d = -0.785
  This means derailed conversations have STRONGLY declining sentiment (attack turn!)
- Pre-attack: sentiment_slope AUC = 0.4273, Cohen's d = -0.205
  Still reversed (stable has slight upward trend, derailed slight downward) but much weaker
- This is a LEVEL/TREND finding, not just volatility — derailed conversations trend more negatively in sentiment even before the attack

## Full Results Tables
Tables generated and ready for thesis Chapter 4. See reports/step_14/ CSVs for full precision.
Format: 54 testable rows (9 skipped AR(1)), grouped by signal then metric category.
