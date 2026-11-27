"""Human annotation tool for validating emotion model scores.

Randomly selects 100 CGA turns (50 stable, 50 derailed, seed=42) and asks
the annotator to rate each for sentiment and anger. Saves progress after
every turn so you can stop and resume anytime.

Usage:
  .venv/Scripts/python.exe scripts/human_annotation.py

Resume after stopping:
  .venv/Scripts/python.exe scripts/human_annotation.py  (auto-resumes)

Compute correlations after finishing:
  .venv/Scripts/python.exe scripts/human_annotation.py --results
"""

import argparse
import csv
import json
import math
import os
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data' / 'processed' / 'cga_extended_scores.csv'
OUTPUT = ROOT / 'data' / 'processed' / 'human_annotations.csv'
SAMPLE_FILE = ROOT / 'data' / 'processed' / 'annotation_sample.csv'

SEED = 42
N_PER_LABEL = 50  # 50 stable + 50 derailed = 100 total

FIELDS = [
    'sample_index', 'conversation_id', 'utterance_id', 'turn_number',
    'label', 'text',
    'model_polarity', 'model_anger', 'model_toxicity', 'model_emo_anger',
    'human_sentiment', 'human_anger',
]


def select_sample():
    """Select 100 random scored turns, stratified by label."""
    csv.field_size_limit(10_000_000)
    with SOURCE.open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))

    scored = [r for r in rows if r['is_empty'] != 'True']

    by_label = {'stable': [], 'derailed': []}
    for r in scored:
        by_label[r['label']].append(r)

    rng = random.Random(SEED)
    sample = []
    for label in ('stable', 'derailed'):
        pool = by_label[label]
        chosen = rng.sample(pool, N_PER_LABEL)
        sample.extend(chosen)

    # Shuffle so annotator doesn't see all stable then all derailed
    rng.shuffle(sample)

    # Build output rows
    result = []
    for i, r in enumerate(sample):
        result.append({
            'sample_index': i,
            'conversation_id': r['conversation_id'],
            'utterance_id': r['utterance_id'],
            'turn_number': r['turn_number'],
            'label': r['label'],
            'text': r['text'],
            'model_polarity': r['polarity'],
            'model_anger': r['anger_score'],
            'model_toxicity': r['toxicity'],
            'model_emo_anger': r['emo_anger'],
            'human_sentiment': '',
            'human_anger': '',
        })
    return result


def save_sample(sample):
    with OUTPUT.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(sample)


def load_sample():
    csv.field_size_limit(10_000_000)
    with OUTPUT.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def compute_results():
    """Compute Spearman correlations between human and model scores."""
    try:
        import numpy as np
        from scipy.stats import spearmanr, pearsonr
    except ImportError:
        print('Install scipy: pip install scipy')
        return

    csv.field_size_limit(10_000_000)
    sample = load_sample()
    annotated = [r for r in sample if r['human_sentiment'] != '' and r['human_anger'] != '']

    if len(annotated) < 10:
        print(f'Only {len(annotated)} annotated turns. Need at least 10 for correlation.')
        return

    print(f'\n=== ANNOTATION RESULTS ({len(annotated)} turns) ===\n')

    # Sentiment: human (-2 to +2) vs model polarity (-1 to +1)
    human_sent = np.array([int(r['human_sentiment']) for r in annotated], dtype=float)
    model_sent = np.array([float(r['model_polarity']) for r in annotated])
    sp_sent, p_sent = spearmanr(human_sent, model_sent)
    pe_sent, pp_sent = pearsonr(human_sent, model_sent)
    print(f'SENTIMENT:')
    print(f'  Spearman rho = {sp_sent:.3f} (p = {p_sent:.2e})')
    print(f'  Pearson r    = {pe_sent:.3f} (p = {pp_sent:.2e})')

    # Anger: human (0-3) vs model anger (0-1)
    human_ang = np.array([int(r['human_anger']) for r in annotated], dtype=float)
    model_ang = np.array([float(r['model_anger']) for r in annotated])
    sp_ang, p_ang = spearmanr(human_ang, model_ang)
    pe_ang, pp_ang = pearsonr(human_ang, model_ang)
    print(f'\nANGER (Baber):')
    print(f'  Spearman rho = {sp_ang:.3f} (p = {p_ang:.2e})')
    print(f'  Pearson r    = {pe_ang:.3f} (p = {pp_ang:.2e})')

    # Also check against Hartmann anger
    model_emo_ang = np.array([float(r['model_emo_anger']) for r in annotated])
    sp_emo, p_emo = spearmanr(human_ang, model_emo_ang)
    pe_emo, pp_emo = pearsonr(human_ang, model_emo_ang)
    print(f'\nANGER (Hartmann P(anger)):')
    print(f'  Spearman rho = {sp_emo:.3f} (p = {p_emo:.2e})')
    print(f'  Pearson r    = {pe_emo:.3f} (p = {pp_emo:.2e})')

    # Also toxicity vs human anger
    model_tox = np.array([float(r['model_toxicity']) for r in annotated])
    sp_tox, p_tox = spearmanr(human_ang, model_tox)
    print(f'\nTOXICITY vs human anger:')
    print(f'  Spearman rho = {sp_tox:.3f} (p = {p_tox:.2e})')

    print(f'\n=== INTERPRETATION ===')
    for name, rho in [('Sentiment', sp_sent), ('Anger (Baber)', sp_ang), ('Anger (Hartmann)', sp_emo)]:
        if abs(rho) > 0.6:
            quality = 'GOOD agreement'
        elif abs(rho) > 0.4:
            quality = 'Decent agreement'
        elif abs(rho) > 0.2:
            quality = 'Weak agreement'
        else:
            quality = 'Poor agreement'
        print(f'  {name}: rho={rho:.3f} -> {quality}')

    # Save results
    results = {
        'n_annotated': len(annotated),
        'sentiment_spearman': sp_sent,
        'sentiment_pearson': pe_sent,
        'anger_baber_spearman': sp_ang,
        'anger_baber_pearson': pe_ang,
        'anger_hartmann_spearman': sp_emo,
        'anger_hartmann_pearson': pe_emo,
        'toxicity_vs_anger_spearman': sp_tox,
    }
    results_path = ROOT / 'reports' / 'human_annotation_results.json'
    with results_path.open('w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
    print(f'\nResults saved to {results_path}')


def annotate():
    """Interactive annotation loop."""
    # Load or create sample
    if OUTPUT.exists():
        sample = load_sample()
        done = sum(1 for r in sample if r['human_sentiment'] != '')
        print(f'Resuming: {done}/100 already annotated.')
    else:
        print('Creating new annotation sample (seed=42, 50 stable + 50 derailed)...')
        sample = select_sample()
        save_sample(sample)
        done = 0

    print()
    print('=' * 60)
    print('ANNOTATION GUIDE')
    print('=' * 60)
    print()
    print('For each turn, rate:')
    print()
    print('SENTIMENT (how positive/negative?):')
    print('  -2 = Strongly negative')
    print('  -1 = Somewhat negative')
    print('   0 = Neutral / factual')
    print('  +1 = Somewhat positive')
    print('  +2 = Strongly positive')
    print()
    print('ANGER (how angry?):')
    print('   0 = No anger')
    print('   1 = Mild irritation')
    print('   2 = Moderate anger')
    print('   3 = Strong anger')
    print()
    print('Type "q" to save and quit.')
    print('Type "s" to skip a turn (leave blank).')
    print('=' * 60)
    print()

    for i, row in enumerate(sample):
        if row['human_sentiment'] != '':
            continue  # Already annotated

        remaining = 100 - i
        text = row['text']
        # Truncate display for very long texts
        display = text if len(text) <= 500 else text[:500] + f'\n[... truncated, {len(text)} chars total]'

        print(f'\n--- Turn {i+1}/100 (remaining: {remaining}) ---')
        print(f'[Conv: {row["conversation_id"]}, Turn {row["turn_number"]}]')
        print()
        print(display)
        print()

        # Get sentiment rating
        while True:
            s = input('Sentiment (-2/-1/0/+1/+2, s=skip, q=quit): ').strip()
            if s.lower() == 'q':
                save_sample(sample)
                done_now = sum(1 for r in sample if r['human_sentiment'] != '')
                print(f'\nSaved! {done_now}/100 annotated. Run again to resume.')
                return
            if s.lower() == 's':
                break
            try:
                val = int(s)
                if val in (-2, -1, 0, 1, 2):
                    break
                print('  Must be -2, -1, 0, +1, or +2')
            except ValueError:
                print('  Must be -2, -1, 0, +1, or +2')

        if s.lower() == 's':
            continue

        sentiment = val

        # Get anger rating
        while True:
            a = input('Anger (0/1/2/3, s=skip, q=quit): ').strip()
            if a.lower() == 'q':
                save_sample(sample)
                done_now = sum(1 for r in sample if r['human_sentiment'] != '')
                print(f'\nSaved! {done_now}/100 annotated. Run again to resume.')
                return
            if a.lower() == 's':
                break
            try:
                val = int(a)
                if val in (0, 1, 2, 3):
                    break
                print('  Must be 0, 1, 2, or 3')
            except ValueError:
                print('  Must be 0, 1, 2, or 3')

        if a.lower() == 's':
            continue

        anger = val

        row['human_sentiment'] = str(sentiment)
        row['human_anger'] = str(anger)

        # Save after every annotation
        save_sample(sample)

    done_final = sum(1 for r in sample if r['human_sentiment'] != '')
    print(f'\nAll done! {done_final}/100 annotated.')
    print('Run with --results to compute correlations.')


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--results', action='store_true',
                        help='Compute and display correlation results')
    args = parser.parse_args()

    if args.results:
        if not OUTPUT.exists():
            print('No annotations found. Run without --results first.')
            return
        compute_results()
    else:
        annotate()


if __name__ == '__main__':
    main()
