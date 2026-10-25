"""PRELIMINARY/PROTOTYPE only: 100 CGA conversations; main pipeline unchanged."""

import csv
import hashlib
import json
import math
import os
import platform
import random
import statistics as stats
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.cache' / 'preliminary_plot_dependencies'))
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / '.cache' / 'preliminary_matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import score_sample as step5

OUT = ROOT / 'reports' / 'preliminary_prototype'
LABELS = ('stable', 'derailed')
METRICS = ('population_sd', 'range', 'mean_absolute_change', 'maximum_shift')
TITLES = ('Population standard deviation', 'Range', 'Mean absolute consecutive change',
          'Maximum absolute consecutive shift')
SIGNALS = {'sentiment': 'polarity', 'anger': 'anger_score'}


def sha(path):
    return hashlib.file_digest(path.open('rb'), 'sha256').hexdigest()


def protected_hashes():
    paths = list((ROOT / 'data').rglob('*')) + list((ROOT / 'scripts').glob('*.py'))
    paths += list((ROOT / '.docs').glob('step_*'))
    paths += [ROOT / '.docs' / 'bachelor_thesis-1.pdf']
    return {p.relative_to(ROOT).as_posix(): sha(p) for p in paths if p.is_file()
            and p != Path(__file__).resolve()}


def write_csv(name, rows):
    with (OUT / name).open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def volatility(values):
    if len(values) < 2:
        raise ValueError('Fewer than two scored turns: stop for user decision.')
    changes = [abs(b - a) for a, b in zip(values, values[1:])]
    return dict(zip(METRICS, (stats.pstdev(values), max(values) - min(values),
                              stats.mean(changes), max(changes))))


def plot(conversations, signal):
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    for ax, metric, title in zip(axes.flat, METRICS, TITLES):
        for pos, label, color in ((0, 'stable', '#2673a6'), (1, 'derailed', '#cc653d')):
            values = sorted(r[f'{signal}_{metric}'] for r in conversations if r['label'] == label)
            # Fixed spacing only for visibility; no random jitter or density estimate.
            offsets = [((i % 9) - 4) * .025 for i in range(len(values))]
            ax.scatter([pos + x for x in offsets], values, s=21, alpha=.65, color=color)
            ax.plot([pos-.23, pos+.23], [stats.mean(values)]*2, color='black',
                    label='Mean' if pos == 0 else None)
            ax.plot([pos-.23, pos+.23], [stats.median(values)]*2, color='black',
                    linestyle='--', label='Median' if pos == 0 else None)
        ax.set_xticks([0, 1], ['Stable (n=50)', 'Derailed (n=50)'])
        ax.set_xlim(-.5, 1.5)
        ax.set_ylim(bottom=0)
        ax.set_title(title, fontsize=10)
        ax.set_ylabel('Volatility (score units)')
        ax.grid(axis='y', alpha=.2)
    axes.flat[0].legend(fontsize=8)
    fig.suptitle(f'PRELIMINARY / PROTOTYPE — {signal.capitalize()} volatility\n'
                 'Attack turns included; one dot per conversation', fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, .94))
    fig.savefig(OUT / f'preliminary_{signal}.png', dpi=160)
    plt.close(fig)


def main():
    before = protected_hashes()
    rows = step5.load_cga(ROOT / 'data' / 'processed' / 'cga_clean.csv')
    groups = defaultdict(list)
    for row in rows:
        groups[row['conversation_id']].append(row)
    rng = random.Random(42)
    chosen = []
    for label in LABELS:
        chosen.extend(rng.sample(sorted(c for c, turns in groups.items()
                                        if turns[0]['label'] == label), 50))
    selected = sorted(chosen)
    groups = {c: sorted(groups[c], key=lambda r: int(r['turn_number'])) for c in selected}
    insufficient = {c: sum(bool(r['text'].strip()) for r in turns)
                    for c, turns in groups.items()
                    if sum(bool(r['text'].strip()) for r in turns) < 2}
    if insufficient:
        raise SystemExit(f'STOP: fewer than two scorable turns: {insufficient}')
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = [dict(conversation_id=c, label=t[0]['label'], total_turns=len(t),
                     scored_turns=sum(bool(r['text'].strip()) for r in t))
                for c, t in groups.items()]
    write_csv('preliminary_sample.csv', manifest)
    print(f'PRELIMINARY: 100 conversations, {sum(len(t) for t in groups.values())} turns', flush=True)
    loaded = []
    for model_id, revision in ((step5.SENTIMENT_MODEL, step5.SENTIMENT_REVISION),
                               (step5.ANGER_MODEL, step5.ANGER_REVISION)):
        options = dict(revision=revision, cache_dir=step5.CACHE, local_files_only=True)
        tokenizer = step5.AutoTokenizer.from_pretrained(model_id, **options)
        model = step5.AutoModelForSequenceClassification.from_pretrained(model_id, **options).to('cpu').eval()
        loaded.append((tokenizer, model))
    (st, sm), (at, am) = loaded
    labels = {int(i): label.lower() for i, label in sm.config.id2label.items()}
    scored, conversations = [], []
    for i, (cid, turns) in enumerate(groups.items(), 1):
        result = step5.score_turns(turns, st, sm, labels, at, am)
        scored.extend(result)
        valid = [r for r in result if not r['is_empty']]
        if len(valid) < 2:
            write_csv('preliminary_turns_scored.csv', scored)
            raise SystemExit(f'STOP: {cid} has {len(valid)} scored turns')
        for r in valid:
            assert all(math.isfinite(r[key]) for key in ('negative', 'neutral', 'positive', 'polarity', 'anger_score'))
            assert math.isclose(sum(r[k] for k in ('negative', 'neutral', 'positive')), 1, abs_tol=1e-6)
        conv = dict(conversation_id=cid, label=turns[0]['label'], total_turns=len(turns),
                    scored_turns=len(valid), empty_turns=len(turns)-len(valid),
                    truncated_turns=sum(r['truncated'] for r in result))
        for signal, column in SIGNALS.items():
            conv.update({f'{signal}_{k}': v for k, v in volatility([r[column] for r in valid]).items()})
        conversations.append(conv)
        print(f'Scored {i}/100 conversations ({len(scored)} turns)', flush=True)
    write_csv('preliminary_turns_scored.csv', scored)
    write_csv('preliminary_conversation_volatility.csv', conversations)
    summary = []
    for signal in SIGNALS:
        for metric in METRICS:
            for label in LABELS:
                values = [r[f'{signal}_{metric}'] for r in conversations if r['label'] == label]
                summary.append(dict(signal=signal, measure=metric, label=label,
                                    conversations=len(values), mean=stats.mean(values), median=stats.median(values)))
        plot(conversations, signal)
    write_csv('preliminary_descriptive_statistics.csv', summary)
    after = protected_hashes()
    assert before == after, 'Protected project files changed during the run'
    # Verify serialized outputs preserve every original field, including full text.
    with (OUT / 'preliminary_turns_scored.csv').open(encoding='utf-8', newline='') as f:
        saved = list(csv.DictReader(f))
    originals = [r for turns in groups.values() for r in turns]
    assert len(saved) == len(originals)
    assert all(all(a[k] == b[k] for k in a) for a, b in zip(originals, saved))
    meta = dict(status='PRELIMINARY / PROTOTYPE ONLY', completed_utc=datetime.now(timezone.utc).isoformat(),
                seed=42, sampling='random.Random(42); sorted IDs; stable then derailed; 50 per label',
                sentiment_model=step5.SENTIMENT_MODEL, sentiment_revision=step5.SENTIMENT_REVISION,
                anger_model=step5.ANGER_MODEL, anger_revision=step5.ANGER_REVISION,
                max_sequence_length=512, text_preprocessing='Step 5 score_turns unchanged',
                sentiment='P(positive) - P(negative)', anger='raw regression output; no clipping',
                prototype_rules=dict(include_attack_turns=True, sd_ddof=0,
                                     empty_turns='retain rows; omit from trajectories; bridge gaps',
                                     fewer_than_two='stop; no exclusion or replacement'),
                formulas=dict(population_sd='sqrt(sum((x_i - mean(x))^2)/n)',
                              range='max(x)-min(x)', mean_absolute_change='sum(abs(x_i-x_(i-1)))/(n-1)',
                              maximum_shift='max(abs(x_i-x_(i-1)))'),
                summary='equal weight per conversation; mean and median per label',
                python=platform.python_version(), torch=step5.torch.__version__,
                transformers=step5.transformers.__version__, numpy=np.__version__,
                matplotlib=matplotlib.__version__, device='cpu', evaluation_mode=True,
                gradients=False, total_turns=len(scored), scored_turns=sum(not r['is_empty'] for r in scored),
                empty_turns=sum(r['is_empty'] for r in scored), truncated_turns=sum(r['truncated'] for r in scored),
                conversation_ids={c: t[0]['label'] for c, t in groups.items()},
                protected_sha256_before=before, protected_sha256_after=after,
                script_sha256=sha(Path(__file__)),
                checks=['100 conversations; 50 per label', '>=2 scored turns per conversation',
                        'finite scores and softmax sums', 'CSV original-field round trip', 'protected hashes unchanged'])
    (OUT / 'preliminary_run.json').write_text(json.dumps(meta, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k: meta[k] for k in ('total_turns','scored_turns','empty_turns','truncated_turns')}), flush=True)
    print('PRELIMINARY experiment complete; protected files unchanged.', flush=True)


if __name__ == '__main__':
    main()
