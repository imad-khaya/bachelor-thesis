# Supervisor presentation

Double-click `index.html`, or open it in Edge, Chrome or Firefox. No server, installation or internet connection is needed. The HTML embeds every chart and can be copied on its own.

Follow the seven numbered sections for a 5–10-minute walkthrough. Click a chart to enlarge it; press Escape or Close to return. Expand method notes if questions arise. Browser printing is supported.

`figures/` contains seven presentation-ready PNGs (200 dpi), including a standalone statistical table. Each includes source and methods notes. The two ECDF figures show all observations with the approved Step 8A convention. Example trajectories reuse the first stable and first derailed examples from Step 5, as approved; they are not representative or matched examples.

`validation.json` records source hashes, count checks, all 16 ECDF checks, and numeric display checks. The presentation adds no statistical tests, estimates or confidence intervals. All original research files are preserved.

`build_dashboard.py` is presentation-only code, separate from the research scripts. From the project root, run `.\.venv\Scripts\python.exe -B presentation/supervisor_dashboard/build_dashboard.py` in the existing environment with `.cache/preliminary_plot_dependencies` available. It refuses to overwrite an existing `index.html`. No rerun is needed to view the dashboard.
