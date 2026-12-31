# Hedge Fund Simulation

[**Open the live Streamlit dashboard →**](https://hedge-fund-simulation-sa.streamlit.app/)

**A $100,000 paper account, six stocks and three monthly selection rules.** Follow the original eight-step example, change one assumption, then inspect the effect on cash, trades and profit. All figures are in US dollars.

A personal quantitative software engineering project by Steven Amet. Educational simulation only. No broker connection, no external capital and no financial advice.

Hover over a **?**, tap it or use **Tab** to see what a figure means. For example, lower the position limit in **Combine** to 20% and open the **Cash target** explanation to see why cash rises to $35,000 with the original inputs. Move the pointer away, tap elsewhere or press **Escape** with the icon focused to close the explanation.

## Run locally

A fresh checkout includes the complete A–F simulation. It starts without a market data account or API keys. Run these commands in the repository with Python 3.12.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local address printed by Streamlit. On a phone, use the numbered menu or **Next** to follow the eight steps. The **Answer key** shows the original numbers as you work. Reset the inputs to undo changes. You can also download the self-contained HTML dashboard from the app.

To deploy your own copy on Streamlit Community Cloud, select your repository, the `main` branch and `app.py` as the entry point.

For the Python calculations, open the [standalone notebook](Hedge-Fund-Simulation.ipynb) in Jupyter and choose **Run All**. The notebook only imports pandas and the Python standard library.

### Three experiments to try

- In **Value**, change B’s earnings per share from $5 to $2 and select **Apply**. B’s yield falls to 4% and E takes its place. Reset before trying the next change.
- In **Combine**, move the position limit from 30% to 20%. D’s target falls by $10,000 and cash rises from $25,000 to $35,000. The cap carries through the walkthrough. The stress slider changes only the shock calculation.
- In **Orders**, enter −50 pending shares for D with the original inputs. The sale is already covered. In **Review**, change closing cash by one dollar to check that the next simulated calculation is paused.

## The eight steps

| Step | Calculation | Result with the supplied inputs |
| --- | --- | --- |
| 1 · Mandate | Allocate 30% each to momentum, value and quality. Hold a cash reserve of at least 10% at rebalance. | Each of the six selections is worth $15,000. |
| 2 · Momentum | Adjusted price one month ago divided by adjusted price twelve months ago, less one. | A at 25% and D at 20%. |
| 3 · Value | Trailing earnings per share divided by current share price. | B at 10% and D at 8%. |
| 4 · Quality | Trailing gross profit divided by latest total assets. | C at 60% and D at 50%. |
| 5 · Combine | Add 15% for each vote, limit the stock to 30% and keep the excess in cash. | A, B and C at 15% each. D at 30%. Cash at 25%. |
| 6 · Stress test | Cut D’s price by 20% and hold all other prices flat. | The target-weight loss falls from $9,000 to $6,000. |
| 7 · Orders | Round target shares down. Subtract holdings and check pending trades. Charge 0.10% on both buys and sales. | A −50, B +100, C +50, D −50. Trades total $25,000. Fees are $25. |
| 8 · Review | Sum price moves and income, subtract fees and reconcile to the account. | Closing cash is $24,975. Closing equity is $98,025. |

### Why the example lost money

A earned $600, B lost $300 and C earned $150. Together they gained $450. D lost $2,400, more than offsetting those gains. Fees reduced the account by another $25. The account lost **$1,975, or 1.975%**.

The $25,000 cash **target** is measured before fees. Actual cash of $24,975 plus $73,050 of shares reconciles to $98,025. At the next hypothetical review D still gets two votes. Dividing $29,407.50 by $184 gives 159 whole shares. With 150 held, the change would be nine shares before checking pending orders.

The worked example leaves the returns for E and F unspecified. The comparison and edited scenarios assume zero for both. The core example holds neither, so this assumption does not change its result. The one-month illustration excludes dividends and interest.

## Optional historical examples

These results are from two optional local runs. The repository excludes market data and generated ledgers. Rebuilding the studies adds an example selector to the app. The historical studies start entirely in cash and use the same fund and benchmark trading rules. The benchmark targets 15% in each stock and 10% cash. Both books pay 0.10% on each purchase and sale.

| Basket | Completed months | Fund net return | Equal-weight return | Fund max drawdown | Fund costs |
| --- | --- | ---: | ---: | ---: | ---: |
| SW, AAPL, MSFT, KO, JNJ, HD | Dec 2025 – Nov 2026 | 28.11% | 20.74% | −6.87% | $497.38 |
| PKG, AAPL, MSFT, KO, JNJ, HD | Jan 2016 – Dec 2025 | 317.54% | 352.36% | −25.33% | $6,660.91 |

These are separate, retrospective simulations. In the shorter sample the fund finished $7,367.98 ahead. Smurfit Westrock was screened all twelve months and earned no top-two selections. Apple contributed the most at $8,909.38 after its fees. At double the trading cost, the fund returned 27.52% versus 20.61% for equal weight.

The longer example changes one company for the **entire** period. The annualised return was 15.36% for the fund and 16.29% for the benchmark. The shorter result does not establish a persistent edge.

| Fixed PKG basket | Fund cumulative | Equal weight cumulative |
| --- | ---: | ---: |
| Development · 2016–2021 | 246.24% | 225.27% |
| Validation · 2022–2023 | −1.42% | 8.31% |
| Final evaluation · 2024–2025 | 22.33% | 28.40% |

All three periods use the same rules without refitting. Positions carry across the boundaries. The basket was selected retrospectively from surviving companies, so the final block is not a prospective trial. Neither study represents all US stocks or a reconstructed index with delistings. Read the [data and methods notes](docs/METHODS.md) before interpreting historical numbers.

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

The report command creates the local CSV ledgers and `output/research.json`. The app adds the historical examples when this file exists. To return to the A–F exercise alone, launch from a clean checkout. Newly downloaded vendor data can differ from the original [reference snapshot](docs/reference-snapshot.json).

## Project map

| Path | Purpose |
| --- | --- |
| `Hedge-Fund-Simulation.ipynb` | Standalone worked A–F example with editable assumptions and an optional CSV export. |
| `src/example.py` | Quick check of the screenshot results using the same order engine as the historical tests. |
| `src/engine.py` | Ranks, position limits, pending order checks, whole-share rebalancing, dividends, splits and daily account values. |
| `src/inputs.py` and `data/` | Source preparation, original filing dates, prices and integrity checks. |
| `src/reports.py` | Benchmark, doubled fees, alternate cap, period summaries and trade ledgers. |
| `report/` and `src/export.py` | Browser interface, interactive example and offline bundler. |
| `output/smurfit/` and `output/decade/` | Reproducible research tables, including each signal, trade and monthly reconciliation. |
| `tests/` | Unit and full-history checks. |

## Credits

The educational A–F scenario and eight-step structure come from Matt Dancho’s educational example for Quant Science. The optional market studies, software and interactive exercises are separate implementations. The [Inter font licence](report/assets/Inter-OFL.txt) is included. Third-party price data and generated reports stay local. Review the data provider’s terms before sharing them.
