# Data and methods

## The retail account

The personal portfolio accepts a positive USD starting balance to the nearest cent. The default is $10,000. Sample positions use 20%, 10%, 10% and 40% in A through D, rounded down to whole shares. Unused dollars stay in cash. The following figures describe the default balance. In **Existing shares** it holds 20 A, 20 B, 10 C and 20 D with $2,000 cash. In **All cash** it holds no shares. The comparison account always starts with the same holdings and cash. The exercise keeps prices, accounting inputs and return assumptions fixed as the opening portfolio changes.

Rebalancing the existing holdings trades $2,500. Building the same portfolio from a deposit trades $7,500. At 0.10%, the difference in cost is $5. Whole shares also affect the next rebalance. A $2,940.75 target at $184 buys only 15 shares, leaving $180.75 of the target unspent.

The optional market studies start the fund and benchmark entirely in cash and rerun every trade at the $10,000 account size. Their ledgers use locally generated files in `data/` and `output/`. Regenerate saved studies with `python -m src.reports` when you change the starting balance. The numbers in the README use the reference snapshot.

## The company history matters

Smurfit Kappa and WestRock combined in July 2024. [The issuer announced NYSE trading under SW starting on 8 July 2024](https://www.smurfitwestrock.com/newsroom/press-releases/2024/smurfit-westrock-makes-its-debut-in-new-york-and-london). The SW price history starts on that date. Earlier rows from the price vendor are deliberately excluded.

The first four complete calendar quarters after the combination ended in December 2024, March 2025, June 2025 and September 2025. All four were available by the 28 November 2025 ranking date. The first simulated rebalance is 1 December 2025. The last completed month is November 2026. A separate 1 December 2026 order calculation in `output/smurfit/december_preview.csv` is excluded from all return statistics.

The second study starts in 2016 and uses Packaging Corporation of America for its entire life. There is no splice between the two packaging companies.

## Source trail

- [Reference manifest](reference-snapshot.json) lists each company's CIK, links to its SEC Company Facts feed, market history and the checksums of the two frozen CSVs. The snapshot contains prices through 30 December 2026. Its exclusive end is 31 December 2026.
- Prices in `data/prices.csv` were retrieved from [Yahoo Finance](https://finance.yahoo.com/) using yfinance. The build compares dates to the NYSE trading calendar. Unadjusted trading prices are reconstructed from split-normalised open and close prices. Adjusted closes are used only for the momentum ratio. Income and splits enter the trading ledger separately.
- Quarterly figures in `data/quarters.csv` use [SEC EDGAR Company Facts](https://www.sec.gov/search-filings/edgar-application-programming-interfaces). The filing accession and availability date are retained. The original 10-Q or 10-K supplies diluted EPS, gross profit and total assets. A `prior_accession` identifies the nine-month report when used to derive Q4. The first 10-Q or 10-K filing is retained for each reporting period. Later amendments are excluded.

The price series and financial data are vendor snapshots retrieved after the periods studied. Filing-date filters reduce look-ahead risk, but historical corrections and the retrospective choice of companies still limit the evidence.

## When information is available

On the last trading day of month t, the model uses adjusted closes from the last sessions of t−12 and t−1. It selects the last four contiguous fiscal quarters whose filing dates fall **strictly before** the signal date. A same-day filing is deferred because the date alone cannot establish that the data was available before the close. The newest period cannot be more than 185 days old. Missing required data stops a run.

Earnings yield divides the sum of four diluted quarterly EPS amounts by the actual close. Earnings per share are adjusted for splits between each filing and the signal. Gross profitability divides four quarters of gross profit by the latest reported assets. If an annual report lacks an explicit fourth-quarter figure, the model subtracts the first nine months from the full year. This gives an approximation for EPS because average share counts and rounding can differ.

## From rankings to cash

1. Rank each measure in descending order. Break equal scores alphabetically. The top two names get 15% each. This is a relative rule with no minimum score threshold.
2. Sum a stock’s votes. Cap the target at 30% of account value. Retain the excess in cash. The benchmark always targets 15% per stock.
3. Divide target dollars by the closing price and round down to whole shares. Subtract the current holding to obtain the signed change. When testing pending orders, subtract only compatible quantities. An opposing or oversized pending instruction is a reason to pause.
4. Use the next session's opening price to simulate the fill. If an opening gap forces a breach of the stock limit, trim the target to fit the pre-fee opening value. If the cash reserve would fall below 10% after fees, remove a share from the most overweight line and recheck. The simulation assumes the check and fill can occur at the same opening price. It cannot guarantee that price in a market.
5. Apply 10 basis points on the absolute value of each order, rounded to the cent. Use integer cents in the ledger. Repeat both accounts at 20 basis points. The 20% position-limit test and the before-cap test use the base fee.
6. Apply stock splits on their effective dates. Credit dividends to prior holders on ex-dates as a simplifying assumption. Revalue at every session close. The limit is a target at rebalance. Prices and costs can cause weights to drift between decisions.

Historical runs include no leverage, shorts, borrowing cost, interest on cash, taxes, foreign-exchange effects, additional spread or price impact. The A–F worksheet lets you compare the same holdings built from two different starting points.

## How to audit a month

Choose `output/smurfit/` or `output/decade/` after running the optional studies. Match files on holding month and symbol. For the reproducible examples, the trade date is the next session after the ranking date.

| File | What to check |
| --- | --- |
| `signals.csv` | Price dates, trailing inputs, filing accessions, factor ranks, votes and targets. |
| `fund_orders.csv` | Starting holdings, requested total shares, signed executed quantity, open, fees, final holdings, dividends and net contribution. A zero order is a hold. |
| `fund_monthly.csv` | Opening equity, turnover, buy and sale totals, closing cash, closing equity and comparison returns. |
| `benchmark_orders.csv` and `benchmark_monthly.csv` | Equivalent records for the equal-weight portfolio. |
| `daily.csv` | Closing equity and drawdown relative to the highest daily value so far, including the initial capital. |
| `attribution.csv` | Price effect, dividends, fees and net profit summed by stock. |
| `performance.csv` | Summary of all scenarios. Returns, weights, turnover and drawdowns are decimals. |
| `periods.csv` | Development, validation and final periods for the ten-year example. |

For each stock, subtract starting value and net purchases from closing value. This gives the price effect. Add dividends and subtract that stock’s trading fees. The six contributions must sum to the change in total equity. Ending cash must equal starting cash plus sales and income, less purchases and fees.

Turnover means gross purchases plus sales divided by starting account equity. The summary averages this measure across months, including the first investment. Annualised growth is the ratio of last to first equity raised to 12 divided by the number of months, less one. For each phase, drawdown resets to the starting equity of that phase.

## Rebuild a separate copy of the input snapshot

For optional retrieval, install the research dependencies and set `SEC_USER_AGENT` with your own identifying name and contact address. The download caches responses. Use a fresh cache when refreshing data.

```bash
python -m src.inputs --cache cache/new --dest runs/new-data --until 2026-12-31
```

Run against the new folder without changing the shipped snapshot.

```python
from pathlib import Path
from src.reports import calculate
from src.engine import Mandate

study, tables = calculate("smurfit", Mandate(cap=.25, fee_bps=15), Path("runs/new-data"))
print(tables["performance"])
```

The calculation windows are fixed in `src/engine.py`. Redownloading a snapshot alone does not extend them. If changing the period, supply the preceding twelve months of prices and four eligible reported quarters for each name, and choose complete holding months. Review any change in checksums or ledger totals before interpreting revised results.
