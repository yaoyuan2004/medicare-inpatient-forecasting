# Forecasting Medicare inpatient payments

How much should last year's hospital stays count toward next year's forecast?

This 2026 follow-up revisits the state-level forecasting component of a 2025 team course project. It studies how the estimate of future hospital stays affects a downstream payment regression.

## Run the analysis

[Open the executed notebook](Medicare_Forecasting.ipynb) for the complete analysis, regression checks and figures. To run it locally, install [requirements.txt](requirements.txt) in a Python environment and open the notebook in Jupyter or VS Code.

For a script-only reproduction, run from this directory:

```sh
python -m pip install -r requirements.txt
python evaluate.py cms_geo
```

The first run downloads 11 annual CMS files and checks their SHA-256 digests against [sources.json](sources.json). Later runs reuse the verified cache. The script writes [results.json](results.json); the notebook independently computes the same 532 year/weight combinations.

## Data

Source: [CMS Medicare Inpatient Hospitals by Geography and Service](https://data.cms.gov/provider-summary-by-type-of-service/medicare-inpatient-hospitals/medicare-inpatient-hospitals-by-geography-and-service), 2014-2024. The filtered panel contains 294,647 state-by-DRG-by-year rows for 50 states and Washington, D.C.

Approximate payments equal discharge counts multiplied by average Medicare payments, in nominal dollars. Counts can include repeated hospital stays. Unreported combinations are filled with zero and may reflect small-cell suppression. DRGs appearing only in a target year contribute to actual totals but have no fitted forecast. Results concern payments represented in these public tables.

## Method

For each forecast year from 2018 through 2024:

1. Use the previous four years to fit one payment regression per diagnosis-related group (DRG), with discharge counts, state intercepts and a common linear year trend.
2. Estimate next-year discharge counts with 76 weighting rules. The most recent year's weight ranges from 25% to 100% in one-percentage-point steps; the earlier three years share the remaining weight equally.
3. Keep that year's regression coefficients fixed across all count rules. Zero estimated stays imply zero predicted payments.
4. Sum DRG predictions within each state and calculate mean absolute error (MAE) across the 51 regions.

The four-year equal-weight rule corresponds to 25%; 100% uses the latest year's discharge count as the next count estimate. Payment regressions still use all four training years. The weight sweep and year-by-year summary use the same seven rolling forecasts.

## Results

All comparisons below use the original four-year equal-weight count rule as the reference. MAE is in millions of U.S. dollars.

| Forecast year | Four-year mean | Latest-year count | MAE reduction |
|---|---:|---:|---:|
| 2018 | 118.27 | 59.25 | 49.9% |
| 2019 | 113.33 | 79.70 | 29.7% |
| 2020 | 164.94 | 157.91 | 4.3% |
| 2021 | 197.22 | 118.04 | 40.1% |
| 2022 | 253.91 | 145.48 | 42.7% |
| 2023 | 240.98 | 112.41 | 53.4% |
| 2024 | 151.67 | 89.31 | 41.1% |
| **Seven-year mean** | **177.19** | **108.87** | **38.6%** |

The latest-year rule has the lowest seven-year mean MAE among the 76 tested weights and lower MAE than equal weighting in each of the seven years. The aggregate reduction is calculated from the two mean MAEs, rather than averaging annual percentage reductions.

An additional diagnostic substitutes recorded target-year discharge counts. Its mean MAE is $88.22 million, 50.2% below the equal-weight reference. This uses information available in hindsight to isolate input error.

The resulting question is when older counts reduce noise and when averaging obscures a persistent change in hospital stays. These results describe a retrospective comparison of count estimates within the same payment-model family.
