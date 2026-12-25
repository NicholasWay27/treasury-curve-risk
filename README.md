# How much of a Treasury curve move fits into three numbers?

A parallel shift is easy to explain. Every maturity moves by the same number of basis points. I wanted to see how much detail that shortcut costs across eight maturities.

**In 2025, three principal components cut reconstruction error from 2.02 to 0.72 basis points.** April made the trade-off especially clear. Monthly root mean squared error (RMSE) was 4.16 basis points for a parallel shift and 0.89 for three factors.

![Monthly error peaks in April for the parallel shift, while the three-factor model stays under one basis point in each month.](comparison.svg)

| Representation | Pooled RMSE (bp) | 95th percentile daily RMSE (bp) | Worst daily RMSE (bp) |
|---|---:|---:|---:|
| Parallel shift | 2.02 | 3.55 | 7.81 |
| One principal component | 1.92 | 3.51 | 7.88 |
| Two components | 0.97 | 1.71 | 3.06 |
| Three components | 0.72 | 1.28 | 2.10 |

## Why I still check the two-year yield

Going from two factors to three cut one-year RMSE from 1.43 to 0.43 basis points, while two-year RMSE edged up from 1.09 to 1.10. I’d use the three-factor summary for a curve overview and report individual errors for maturities that matter to a particular portfolio.

## How I tested the shortcut

- **Inputs.** The [snapshot](yields.csv) covers 998 yield observations from January 3, 2022 through December 31, 2025. I took consecutive differences in the 1, 2, 3, 5, 7, 10, 20 and 30-year par yields and multiplied percentage-point changes by 100. Some intervals span weekends or holidays.
- **Fit.** I centered the 748 changes ending in 2022–2024 and used singular value decomposition. Keeping the columns in basis points gives each maturity equal weight in squared error. The first three directions resemble level, slope and curvature. Together they explained 98.73% of training variance.
- **Test.** For the 249 changes ending in 2025, I held the training means and directions fixed. Both methods used the same centered observations. The benchmark projects each change onto a common direction with equal weights. Pooled RMSE combines all dates and maturities. The tail columns summarize daily RMSE across the eight maturities. [See the loadings and errors](results.json).

This exercise compresses a move after observing it. Forecasting tomorrow’s yields or estimating portfolio losses would require a different test. One held-out year also leaves open how the model performs in other rate environments.

## Reproduction

In an isolated Python 3.12.4 environment, run `python -m pip install -r requirements.txt`, then `python run.py` and `python -m unittest -v`. No random sampling is used. The pinned NumPy build reads the included [snapshot](yields.csv) offline. Tests check the unit conversion, calendar split, orthogonal reconstruction and benchmark.

To check for source revisions, run `python fetch.py candidate.csv` and compare with the snapshot. The extraction script downloads four annual files, selects eight columns and records yields to two decimals. The build checks the committed snapshot fingerprint.

## Where the project started

I learned principal component analysis in Penn State STAT 505. For this portfolio I applied it to Treasury rates and chose a parallel shift as a benchmark a risk analyst could interpret. I used AI to help build and test the Python analysis.

Data come from the U.S. Department of the Treasury, [Daily Treasury Par Yield Curve Rates](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value=2025), via its [public XML feed](https://home.treasury.gov/treasury-daily-interest-rate-xml-feed). The included extract contains government rate observations only. All calculations and interpretations are independent.
