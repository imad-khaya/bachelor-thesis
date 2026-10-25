# Project workflow

- Implement only the step explicitly requested. Do not continue to later steps automatically.
- Treat `.docs/bachelor_thesis-1.pdf` as the main source of truth for methodology and terminology.
- Never make hidden methodological, preprocessing, modeling, filtering, scoring, statistical, or data-handling decisions. If a new decision is required, stop and ask before implementing it.
- Never change an approved decision without explicit approval.
- Keep implementations simple. Do not overengineer or add unrequested features, analyses, models, metrics, preprocessing, or optimizations.
- Suggestions are allowed, but do not implement them without approval.
- Never modify raw/original data. Store processed outputs separately and never silently remove or alter data.
- Keep important steps reproducible. Record relevant models, versions, formulas, parameters, and fixed random seeds when applicable.
- For every requested project step, create or update a concise Markdown report in `.docs`. Include what was done, key results, problems or limitations, files created, and a short plain-language summary at the end.
- When a meaningful research observation, limitation, unexpected model behavior, data-quality issue, or methodological concern is found, add it to `.docs/observations.md`. Do not record routine implementation details.
- An observation does not authorize a methodological change. Ask before changing the methodology.
- The goal is to answer the thesis research questions, not to build a production NLP system. The dataset, pretrained models, scripts, and pipeline are tools for measuring and comparing emotional volatility.
- Before adding complexity, ask whether it is necessary for measuring emotional volatility or comparing stable and derailed conversations. If not, do not implement it.