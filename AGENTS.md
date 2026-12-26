# Medicare inpatient payment forecasting

- Preserve the study's scope: 2014-2024 CMS state-level tables, 50 states and Washington, D.C., and seven rolling forecast years from 2018 through 2024.
- Use `sources.json` for data URLs and SHA-256 digests. Cache downloads in `cms_geo/`; keep downloads and credentials out of Git.
- `evaluate.py` and `Medicare_Forecasting.ipynb` implement the same experiment. Each payment-model fit uses the four preceding years. Compare count weights with that year's fitted payment models held fixed.
- Compute results in code. Regenerate `results.json` after executable changes and check it against the notebook's outputs. Never change a numerical result only in prose or saved output.
- Keep notebook cells in execution order, retain useful checks and figures, and review saved outputs after changing executable cells. Markdown-only edits should preserve code and numerical outputs.
- Keep the retrospective weight-selection protocol and the actual-count diagnostic distinct in explanations. Report verified scope and results without inventing impact or method novelty.
- Keep the README and methods document aligned with the runnable files. Use ordinary focused commits and preserve unrelated work.
