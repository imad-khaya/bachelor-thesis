# Emotional Volatility and Conversational Stability

Bachelor thesis — TU Darmstadt, Computer Science

**Research question:** Do derailed Wikipedia conversations exhibit higher emotional volatility than stable ones, and can variability metrics distinguish between the two groups before an attack occurs?

## Repository structure

```
├── data/
│   ├── raw/                        # Original CGA-WIKI corpus (unchanged)
│   └── processed/                  # Cleaned, scored, and aggregated data
├── scripts/                        # Analysis pipeline (numbered by step)
├── reports/                        # Statistical results (CSV outputs)
├── docs/                           # Pipeline documentation and methodology notes
├── template-thesis/                # LaTeX thesis and figures
├── requirements.txt                # Python dependencies
└── README.md
```

## Pipeline overview

| Step | Script | Description |
|------|--------|-------------|
| 1 | `01_inspect_cga.py` | Download and inspect the CGA-WIKI corpus |
| 2A | `02a_assess_ordering.py` | Assess conversation turn ordering quality |
| 2B | `02b_create_clean.py` | Export the 3,342 reliably ordered conversations |
| 3 | `03_test_sentiment.py` | Validate sentiment model on test sentences |
| 4 | `04_test_anger.py` | Validate anger model on test sentences |
| 5 | `05_score_sample.py` | Score a 20-conversation sample (also used as module by Step 6) |
| 6 | `06_score_full.py` | Score all 20,850 turns with sentiment and anger models |
| 7 | `07_compute_volatility.py` | Compute 4 volatility metrics per conversation |
| 8A | `08a_descriptive_stats.py` | Descriptive statistics and ECDF plots |
| 8B | `08b_dependence_review.py` | Review page-clustering metadata |
| 8B | `08b_statistical_evaluation.py` | Page-clustered OLS tests and ROC AUC |
| 10 | `10_length_analysis.py` | Length-adjusted volatility comparison |
| 11 | `11_pre_attack_analysis.py` | Pre-attack sensitivity analysis |
| 12 | `12_score_extended.py` | Score toxicity and Hartmann emotion signals |
| 13 | `13_compute_extended_volatility.py` | Compute 7 metrics for all 9 signals |
| 14 | `14_evaluate_extended.py` | Full statistical evaluation (54 testable measures) |
| — | `human_annotation.py` | Interactive human annotation tool for validation |
| — | `fig1–fig4_*.py` | Generate thesis figures |

## Reproduction

### Setup

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows
pip install -r requirements.txt
```

### Run the pipeline

Scripts are designed to be run from the project root. Each script refuses to overwrite existing outputs.

```bash
# Step 1: Download and inspect dataset
python scripts/01_inspect_cga.py --download

# Steps 2–7: Data cleaning, scoring, volatility computation
python scripts/02a_assess_ordering.py
python scripts/02b_create_clean.py
python scripts/03_test_sentiment.py
python scripts/04_test_anger.py
python scripts/06_score_full.py          # ~2 hours on CPU
python scripts/07_compute_volatility.py

# Steps 8–11: Statistical analysis (original 2 signals × 4 metrics)
python scripts/08a_descriptive_stats.py
python scripts/08b_dependence_review.py
python scripts/08b_statistical_evaluation.py
python scripts/10_length_analysis.py
python scripts/11_pre_attack_analysis.py

# Steps 12–14: Extended analysis (9 signals × 7 metrics)
python scripts/12_score_extended.py      # ~3 hours on CPU
python scripts/13_compute_extended_volatility.py
python scripts/14_evaluate_extended.py

# Figures
python scripts/fig1_trajectory.py
python scripts/fig2_auc_comparison.py
python scripts/fig3_dominance.py
python scripts/fig4_heatmap.py
```

### Pre-computed outputs

All processed data and report CSVs are included in the repository. The scripts above can regenerate them from the raw dataset, but this requires downloading the HuggingFace models and several hours of CPU inference.

## Emotion models

| Signal | Model | Revision |
|--------|-------|----------|
| Sentiment | `cardiffnlp/twitter-roberta-base-sentiment-latest` | `3216a57f` |
| Anger (Baber) | `garrettbaber/twitter-roberta-base-anger-intensity` | `1c4db45f` |
| Toxicity | `unitary/unbiased-toxic-roberta` | `36295dd8` |
| Emotions (Hartmann) | `j-hartmann/emotion-english-distilroberta-base` | `0e1cd914` |

## Key results

- **Dataset:** 3,342 conversations (1,665 stable, 1,677 derailed) from CGA-WIKI
- **54 testable measures** (9 signals × 7 metrics, minus 9 NaN AR(1))
- Full conversation: 34/54 significant after Holm correction
- Length-adjusted: 33/54 significant
- Pre-attack (attack turn removed): 30/54 significant
- Pre-attack + length-adjusted: 27/54 significant
- **Best pre-attack AUC:** Hartmann P(anger) mean absolute change = 0.5955
- **Human validation:** sentiment ρ = 0.617, Baber anger ρ = 0.475
