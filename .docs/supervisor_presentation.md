# Supervisor presentation of existing thesis results

## Scope and outputs

Created an offline HTML dashboard for a 5–10-minute supervisor walkthrough,
following the user's approved seven-section plan. It covers the pipeline,
dataset, real emotion trajectories, distributions, statistical results, AUCs,
and research conclusions with limitations.

- `presentation/supervisor_dashboard/index.html`: standalone dashboard; open directly in a browser. All charts and styles are embedded.
- `presentation/supervisor_dashboard/figures/`: seven PNG figures at 200 dpi, including a statistical results table.
- `presentation/supervisor_dashboard/README.md`: opening and reproduction instructions.
- `presentation/supervisor_dashboard/build_dashboard.py`: presentation-only rendering and source checks.
- `presentation/supervisor_dashboard/validation.json`: figure sources, hashes and numerical checks.
- `presentation/supervisor_dashboard/check_browser.cjs` and `browser_validation.json`: local browser checks.
- `presentation/supervisor_dashboard/browser_*.png`: browser review screenshots.

No research scripts, datasets, existing reports or result files were changed.
No models, statistical tests, effect-size calculations or AUC calculations were
rerun. Existing observations already document the findings; no new research
observation was introduced by this presentation.

## Approved presentation conventions

The illustrations reuse the first stable and first derailed conversations shown
in Step 5: `11590681.121810.121810` and `118488229.39633.39633`. The user approved
this selection. Captions identify them as illustrative, not representative or a
matched pair. Scores and volatility values come directly from the full Step 6
and Step 7 outputs. No example turns are missing or truncated. Existing attack
annotations supply the markers.

Distribution figures use the approved Step 8A ECDF convention, all observations,
and shared group axes within each panel. Means and medians are read from the
saved group summaries. Different panel scales are disclosed. No bins, smoothing,
new filters or estimates were added. AUCs retain their original direction and
appear on a common 0–1 axis with the 0.5 reference marked.

## Findings preserved

All eight mean differences remain significant after the approved Holm correction.
Sentiment MAC has adjusted p=0.0455024. Anger range has the highest observed AUC,
0.7937848, with rank-biserial correlation 0.5875697. The dashboard distinguishes
these estimates from p-values and explicitly avoids claims of statistically
superior AUC, classification accuracy or prospective prediction.

## Validation and limitations

Checked counts and source hashes against the completed run metadata. Displayed
statistical values match the existing CSVs. All 16 ECDF curves were checked at
every unique value. Embedded numerical results round-trip correctly. Hashes of
all pre-existing files under `data/`, `reports/`, `scripts/` and `.docs/` matched
before and after generation.

All seven PNG figures were visually reviewed. An initially clipped AUC annotation
was repositioned. Vector font outlines were embedded to prevent browser font
substitution. Headless Edge at 1440×1100 confirmed seven sections, six embedded
chart images, eight statistical table rows, successful image loading, working
chart enlargement and closing, no horizontal overflow, and zero external resource
requests. Browser screenshots were visually reviewed. Other browsers were not
individually tested.

The presentation retains the research limitations: attack-turn inclusion, model
domain and calibration errors, ordering exclusions, conversation-length effects,
matched conversations, page dependence, empty-turn gaps and truncated inputs.
It introduces no methodological changes.

## Short plain-language summary

The completed results are ready to show in a browser. Open `index.html`, follow
the numbered sections, and click charts to enlarge them. The PNGs can also be
used in slides. The original research files and findings are unchanged.
