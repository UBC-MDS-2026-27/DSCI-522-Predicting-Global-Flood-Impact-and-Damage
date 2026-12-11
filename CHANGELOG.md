# Changelog

## Fixes from earlier feedback (Milestone 4)

- **TA, Milestone 1:** `LICENSE.md` stated `Attribution-NonCommercial-ShareAlike 4.0` while the abbreviation (`CC BY-NC-ND 4.0`) and full text were `NoDerivatives`. Updated line 17 of `LICENSE.md` to `Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0)`. ([#99](https://github.com/UBC-MDS-2026-27/DSCI-522-Predicting-Global-Flood-Impact-and-Damage/pull/99))
- **Peer review (reviewer: @clarissaxnada):** Broken blank numbered item (`2.`) under "Add or Update a Package" in `CONTRIBUTING.md`. Reformatted the numbered steps and sub-bullets cleanly. ([#103](https://github.com/UBC-MDS-2026-27/DSCI-522-Predicting-Global-Flood-Impact-and-Damage/pull/103))
- **Peer review (reviewer: @clarissaxnada):** `import pandas as pd` code was exposed at the top of the rendered HTML report. Added `execute: echo: false` to `analysis/flood_fatality_prediction_report.qmd`. ([#103](https://github.com/UBC-MDS-2026-27/DSCI-522-Predicting-Global-Flood-Impact-and-Damage/pull/103))
- **Peer review (reviewer: @shravnchandr):** Report was missing author affiliations. Added UBC Master of Data Science affiliations to all authors in `analysis/flood_fatality_prediction_report.qmd`. ([#103](https://github.com/UBC-MDS-2026-27/DSCI-522-Predicting-Global-Flood-Impact-and-Damage/pull/103))



- **Peer review (reviewer: <@clarissaxnada> <@shravnchandr>)** The reported test F1 score and accuracy in the report were inconsistent with the generated evaluation results in `results/test_scores.csv`. Replaced numbers with Python expressions in `analysis/flood_fatality_prediction_report.qmd` to ensure that the report automatically update whenever the analysis is rerun. Verified consistency by successfully rendering and reviewing the updated HTML report. ([#109](https://github.com/UBC-MDS-2026-27/DSCI-522-Predicting-Global-Flood-Impact-and-Damage/pull/109))
