# How many factors describe a daily Treasury curve move?

Can a risk analyst summarize a change in eight yields with a single parallel shift, or does that hide too much variation between maturities?

**Three factors reduced 2025 reconstruction error from 2.02 to 0.72 basis points**, a 64% reduction versus a parallel shift. The gap was widest in April, when monthly error fell from 4.16 to 0.89 basis points. For a compact daily summary I would use three factors and retain a separate two-year error check.

![Monthly error peaks in April for the parallel shift, while the three-factor model stays under one basis point in each month.](comparison.svg)

| Representation | Pooled RMSE (bp) | 95th percentile daily RMSE (bp) | Worst daily RMSE (bp) |
|---|---:|---:|---:|
| Parallel shift | 2.02 | 3.55 | 7.81 |
| One principal component | 1.92 | 3.51 | 7.88 |
| Two components | 0.97 | 1.71 | 3.06 |
| Three components | 0.72 | 1.28 | 2.10 |

An aggregate gain need not reach every maturity. Adding the third component reduced one-year error from 1.43 to 0.43 bp but slightly increased two-year error from 1.09 to 1.10 bp. The three-factor model had its largest daily residual on August 5.

## Design and limitations

The input contains 998 dates from January 3, 2022 to December 31, 2025. Columns are Treasury par yields in percent at 1, 2, 3, 5, 7, 10, 20 and 30 years. Multiply consecutive observed changes by 100 to obtain basis points. Holidays and weekends can lengthen an observation interval.

Center the 748 changes ending in 2022–2024 using training means. Use singular value decomposition on unscaled changes so each maturity has equal weight in squared basis-point error. Freeze these means and axes. The leading components resemble a common move, a slope change and curvature. Together they account for 98.73% of training variance.

For each of the 249 changes ending in 2025, project the observed movement onto the frozen axes. The parallel benchmark projects the same centered movement onto an equal-weight direction. Pooled RMSE weights each date and maturity equally. The daily tail measure first takes RMSE across maturities within each day. [Results](results.json) include loadings, monthly errors and errors by maturity.

These scores use the day's observed rates. They measure compression accuracy, not next-day prediction or gains on a bond portfolio. One evaluation year cannot establish durability across regimes. Par yields are interpolated, and portfolio sensitivity depends on cash flows.

## Reproduction

In an isolated Python 3.12.4 environment, run `python -m pip install -r requirements.txt`, then `python run.py` and `python -m unittest -v`. No random sampling is used. The pinned NumPy build reads the included [snapshot](yields.csv) offline. Tests check the unit conversion, calendar split, orthogonal reconstruction and benchmark.

To check for source revisions, run `python fetch.py candidate.csv` and compare with the snapshot. The extraction script downloads four annual files, selects eight columns and records yields to two decimals. The build checks the committed snapshot fingerprint.

## Origin

This AI-assisted portfolio study extends the principal component methods I studied in Penn State STAT 505 to a new financial question. The Treasury analysis and Python code are new. No stock homework, course code or private financial records are included.

Data come from the U.S. Department of the Treasury, [Daily Treasury Par Yield Curve Rates](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value=2025), via its [public XML feed](https://home.treasury.gov/treasury-daily-interest-rate-xml-feed). The included extract contains government rate observations only. All calculations and interpretations are independent.
