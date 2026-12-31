# Hedge Fund Simulation

[**Open the live Streamlit dashboard →**](https://hedge-fund-simulation-sa.streamlit.app/)

## Choose your own starting balance

Enter a positive amount in **Starting balance (USD)**. The default is $10,000. Try `5000`, `$5,000.50` or `5k`, then press Enter or tap outside the field. The model recalculates the budget, whole shares, benchmark, trading costs and closing balance. If a target is too small to buy one share, that money stays in cash.

How much of the default $10,000 account ends up in one stock if three strategies pick it? In this example, the votes give stock D $4,500. A 30% limit brings that down to $3,000, so a 20% fall in D alone would cost the account $600.

Manage a personal paper portfolio using momentum, value and quality. Rank six fictional stocks each month, buy whole shares, keep a cash reserve and compare the result with an equal-weight portfolio after fees.

**Created by Steven Amet** for quantitative software engineering research. This is a hypothetical simulation in US dollars. It uses no outside capital and has no broker connection. It provides no investment advice.

### Choose a starting point

Open **01 · Mandate**. Set your balance first. **Existing shares** starts with 20%, 10%, 10% and 40% in A through D, rounded down to whole shares. Changing the amount restores these sample quantities and clears statement and order checks. Your scores and position limit stay in place.

Enter whole shares for any of the six fictional stocks. Press Enter or tap outside a field to update the cash balance. For example, changing A from 20 to 10 shares frees up $1,000 and leaves $3,000 cash. Holdings above your starting balance pause the simulation until you reduce the quantities. **All cash** starts with your entire deposit available. Switch back to restore your edited holdings.

Choose any of the eight steps from **Step** or use **Next**. The public simulation covers one fictional month and requires no date selection. **Holding month** is only available in a historical study with saved monthly results. The **Answer key** uses your balance and selected starting point with the original scores and limit. Worked figures below use the default $10,000.

| Default one-month example | Existing shares | All cash |
| --- | ---: | ---: |
| Shares owned before trading | $8,000 | $0 |
| Cash before trading | $2,000 | $10,000 |
| Purchases | $1,000 | $7,500 |
| Sales | $1,500 | $0 |
| Trading costs at 0.10% | $2.50 | $7.50 |
| Cash after trading | $2,497.50 | $2,492.50 |
| Gain or loss after fees | −$197.50 | −$202.50 |
| **Closing account** | **$9,802.50** | **$9,797.50** |

Both paths end up with the same four positions. Starting from cash costs $5 more because more money has to trade. Neither example uses borrowing, margin, short sales or fractional shares. There is no cash interest, dividend income, tax or currency conversion in the A–F month.

Use the **?** icons beside fields, metrics and table headings for explanations. On a phone you can swipe across a wide table to see every column.

### Three experiments to try

- In **Value**, change B’s earnings per share from $5 to $2 and press Enter or tap outside the field. B’s yield falls to 4% and E takes its place. Reset before trying the next change.
- In **Combine**, lower the position limit from 30% to 20%. D’s target falls by $1,000 and cash rises from $2,500 to $3,500 before fees. The cap carries through the walkthrough. The price shock only affects the stress test.
- In **Orders**, use the default **Existing shares** example and enter −5 pending shares for D. The sale is already covered. In **Review**, change closing cash by one dollar to check that the next simulated calculation pauses.

## The eight steps

| Step | Calculation | Default rebalance |
| --- | --- | --- |
| 1 · Mandate | Allocate 30% each to momentum, value and quality. Keep at least 10% cash at rebalance. | Each strategy has $3,000. Each selection is worth $1,500. |
| 2 · Momentum | Adjusted price one month ago divided by adjusted price twelve months ago, less one. | A at 25% and D at 20%. |
| 3 · Value | Trailing earnings per share divided by current share price. | B at 10% and D at 8%. |
| 4 · Quality | Trailing gross profit divided by latest total assets. | C at 60% and D at 50%. |
| 5 · Combine | Add 15% for each vote, limit the stock to 30% and keep the excess in cash. | A, B and C at $1,500 each. D at $3,000. Cash at $2,500. |
| 6 · Stress test | Cut D’s price by 20% and hold all other prices flat. | The target-weight loss falls from $900 to $600. |
| 7 · Orders | Round target shares down. Subtract holdings and check pending trades. Charge 0.10% on buys and sales. | Sell 5 A, buy 10 B, buy 5 C and sell 5 D. Fees total $2.50. |
| 8 · Review | Sum price moves and income, subtract fees and reconcile to the account. | Closing cash is $2,497.50. Closing equity is $9,802.50. |

### Why the account lost money

A earned $60, B lost $30 and C earned $15. Together they gained $45. D fell 8% and lost $240. After fees the account lost **$197.50, or 1.975%**. The $7,305 in shares plus $2,497.50 in cash reconcile to the $9,802.50 closing balance.

The equal-weight account targets $1,500 in each stock and $1,000 in cash. At $200 a share it can buy only seven shares of D, leaving $100 of that allocation unspent. With E and F assumed flat, the benchmark ends at $9,925.98. The three-strategy account trails by $123.48 after fees.

### Why the next D trade is zero

Assume D keeps two votes. Its next target is 30% of $9,802.50, or $2,940.75. At $184 per share, 16 shares cost $2,944. That is $3.25 over the target. The model rounds down to 15 shares, exactly what the account already holds.

## Run locally

A fresh checkout includes both starting points and all eight steps. Run these commands in the repository with Python 3.12. The example needs no credentials or market data account.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the address printed by Streamlit. **Reset inputs** keeps the chosen balance and restores the original holdings, scores and 30% limit for the selected starting point. Edits last for the current Streamlit session. Export edited orders from step 7 or the ledger from step 8. **Download the offline example** opens a separate HTML version at your chosen balance, with the original presets and its own balance and score controls.

To deploy your own copy on Streamlit Community Cloud, select your repository, the `main` branch and `app.py` as the entry point.

For the Python calculations, open the [standalone notebook](Hedge-Fund-Simulation.ipynb) and choose **Run All**. Change `capital` in the first cell to set your balance. Set `start_in_cash = True` to simulate the first investment. The notebook only imports pandas and the Python standard library.

## Optional historical examples

The saved historical results use a separate fixed starting value of **$10,000 in cash** for both accounts. Changing the retail balance leaves those historical studies unchanged. The model recalculates whole-share orders, uninvested cash, dividends and fees each month. These results come from two separate local studies. The public repository excludes market data and generated ledgers.

| Basket | Completed months | Fund net return | Equal-weight return | Fund max drawdown | Fund costs |
| --- | --- | ---: | ---: | ---: | ---: |
| SW, AAPL, MSFT, KO, JNJ, HD | Dec 2025 – Nov 2026 | 27.38% | 18.63% | −6.66% | $47.86 |
| PKG, AAPL, MSFT, KO, JNJ, HD | Jan 2016 – Dec 2025 | 305.96% | 335.42% | −24.53% | $645.99 |

The shorter run ended at $12,737.67 against $11,862.78 for equal weight, a difference of $874.89. Smurfit Westrock was eligible for all twelve months and earned no top-two selections. Apple contributed the most at $873.31 after its fees. At double the trading cost the strategy returned 26.90% versus 18.50% for equal weight.

The longer example uses Packaging Corporation of America for the entire period. The strategy ended at $40,596.01 against $43,541.58 for equal weight. Annualised growth was 15.04% and 15.85% respectively.

| Fixed PKG basket | Fund cumulative | Equal weight cumulative |
| --- | ---: | ---: |
| Development · 2016–2021 | 237.42% | 213.75% |
| Validation · 2022–2023 | −1.58% | 8.77% |
| Final evaluation · 2024–2025 | 22.24% | 27.58% |

The same rules and positions carry across all three periods. The baskets were selected in hindsight from surviving companies, which limits what these results can establish. They do not represent the entire US stock market. Read the [data and methods notes](docs/METHODS.md) before interpreting historical numbers.

## Tests, notebook and optional research data

Use `python -m src.example` for the worked ledger in the terminal. To export the dashboard to `output/Hedge-Fund-Simulation.html`, run `python -m src.export`.

```bash
python -m pip install -r requirements-research.txt
python -m pytest -q
python -m jupyterlab Hedge-Fund-Simulation.ipynb
```

The offline checks exercise the Streamlit entry point, exported dashboard, notebook, rankings, cash, stress test, order checks and reconciliation. The historical tests run when the optional inputs are present.

The optional browser tests check the question marks with touch, keyboard and mouse input. To include them, run `python -m pip install playwright` and `python -m playwright install chromium` before running pytest. You can also set `CHROMIUM_PATH` to an existing Chromium executable.

### Recreate the historical examples privately

Use the original `data/` folder if available, or set `SEC_USER_AGENT` locally to your name and contact address and run `python -m src.inputs` to retrieve a new snapshot. [Data and methods](docs/METHODS.md) explains the dates, sources and limitations. Keep credentials and raw data outside Git.

```bash
python -m src.reports
python -m src.export
python -m pytest -q
python -m streamlit run app.py
```

The report command creates the local CSV ledgers and `output/research.json`. The app offers **Explore historical studies** when both saved studies have holding months. Missing or incomplete files leave the retail form available. To return to the A–F exercise alone, launch from a clean checkout. Newly downloaded vendor data can differ from the original [reference snapshot](docs/reference-snapshot.json).

## Project map

| Path | Purpose |
| --- | --- |
| `Hedge-Fund-Simulation.ipynb` | Standalone worked A–F example with editable assumptions and an optional CSV export. |
| `app.py`, `src/dashboard.py`, `src/cards.py` | Native Streamlit navigation, editable holdings, factor inputs and portfolio review. |
| `src/example.py` | Both starting portfolios, with the same whole-share order engine as the historical tests. |
| `src/engine.py` | Ranks, position limits, pending order checks, whole-share rebalancing, dividends, splits and daily account values. |
| `src/inputs.py` and `data/` | Source preparation, original filing dates, prices and integrity checks. |
| `src/reports.py` | Benchmark, doubled fees, alternate cap, period summaries and trade ledgers. |
| `report/` and `src/export.py` | Browser interface, interactive example and offline bundler. |
| `output/smurfit/` and `output/decade/` | Reproducible research tables, including each signal, trade and monthly reconciliation. |
| `tests/` | Unit and full-history checks. |

## Credits

The eight-step structure and the A–F inputs are adapted from Matt Dancho’s example for Quant Science. The retail edition recalculates trades and results for a $10,000 account. The optional market studies, software and interactive exercises are separate implementations. The [Inter font licence](report/assets/Inter-OFL.txt) is included. Third-party price data and generated reports stay local. Review the data provider’s terms before sharing them.
