# Medicare Inpatient Payment Forecasting

**How much of the past should a forecast use?**

This personal study revisits a question from the state-level forecasting component I completed in R for a five-person course project: how much forecast error comes from estimating future hospital stays, and can a different use of historical counts improve the forecast?

The Python analysis uses a new state-level CMS panel. It keeps each year's payment regressions fixed while comparing how much weight to give recent discharge counts.

## Start here

- **[Executed notebook](Medicare_Forecasting.ipynb)**: data preparation, regression checks, input-error diagnosis, a weight sweep and annual comparisons, with saved figures.
- [Methods and annual results](METHODS.md)
- [Reproduction script](evaluate.py) and [computed results](results.json)
- [Official data URLs and SHA-256 digests](sources.json)

## From diagnosis to a forecasting question

Substituting recorded hospital stays helps isolate error from the count estimate. A forecast, however, needs an estimate available before those stays occur. In the North Carolina example, the four-year mean remains well above the latest count after a sustained decline. This motivates testing whether the estimate should place more weight on recent observations.

## Follow-up result

Using CMS state-level data from **2014-2024** for **50 states and Washington, D.C.**, I compared 76 discharge-count weighting rules over seven annual forecasts, each fitted on the preceding four years.

| Discharge-count estimate | Mean state-level payment MAE, 2018-2024 |
|---|---:|
| Four-year equal-weight average | $177.19 million |
| Latest year's count | $108.87 million |

The latest-year count rule reduced historical mean MAE by **38.6%**, with lower MAE in **all seven forecast years** relative to the original four-year-average rule. Both rules feed the same fitted payment regressions in each year. The weight sweep and the annual summary use the same seven rolling forecasts.

![Mean state-level payment error by forecast year](assets/annual_mae.png)

## Reproduce

```sh
python -m pip install -r requirements.txt
python evaluate.py cms_geo
```

The script and notebook download the annual public CMS tables and verify their hashes. The executed notebook includes the full analysis and plots; raw downloads remain in a local cache.

## Interpretation

All four historical years still inform the payment regressions. The selected rule uses only the most recent count to estimate the next count. The result raises a further question: when does averaging older observations reduce noise, and when does it obscure a lasting change in hospital stays?
