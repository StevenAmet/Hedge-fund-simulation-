"""Rebuild a frozen, first-filed USD research dataset from SEC and Yahoo sources."""

import argparse
import hashlib
import json
import os
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data"
ISSUERS = {
    "SW": (2005951, "Smurfit Westrock", "Packaging"),
    "AAPL": (320193, "Apple", "Technology"),
    "MSFT": (789019, "Microsoft", "Technology"),
    "KO": (21344, "Coca-Cola", "Beverages"),
    "JNJ": (200406, "Johnson & Johnson", "Healthcare"),
    "HD": (354950, "Home Depot", "Retail"),
    "PKG": (75677, "Packaging Corp. of America", "Packaging"),
}
MAIN = ("SW", "AAPL", "MSFT", "KO", "JNJ", "HD")
DECADE = ("PKG", *MAIN[1:])
TAGS = {
    "eps": ("EarningsPerShareDiluted", "USD/shares"),
    "gp": ("GrossProfit", "USD"),
    "assets": ("Assets", "USD"),
}


def download(folder, until):
    import requests
    import yfinance as yf

    ua = os.environ.get("SEC_USER_AGENT", "")
    if not ua:
        raise ValueError("Provide SEC_USER_AGENT with your name and contact address")
    folder.mkdir(exist_ok=True, parents=True)
    for symbol, (cik, _, __) in ISSUERS.items():
        dest = folder / (symbol + ".json")
        if not dest.exists():
            r = requests.get(
                f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json",
                headers={"User-Agent": ua},
                timeout=45,
            )
            r.raise_for_status()
            if int(r.json()["cik"]) != cik:
                raise ValueError(symbol)
            dest.write_bytes(r.content)
            time.sleep(0.8)
        prices = folder / (symbol + ".csv")
        if not prices.exists():
            data = yf.Ticker(symbol).history(
                start="2014-12-01", end=until, auto_adjust=False, actions=True, repair=False
            )
            if data.empty:
                raise ValueError("No quotes for " + symbol)
            data.to_csv(prices)
            time.sleep(2.5)


def market(symbol, path):
    bars = pd.read_csv(path)
    bars["date"] = pd.to_datetime(bars["Date"].str[:10])
    bars = bars.sort_values("date")
    if symbol == "SW":
        # The vendor series before the NYSE listing is not the combined NYSE security.
        bars = bars[bars.date >= "2024-07-08"].copy()
    if bars.date.duplicated().any() or (bars.Volume <= 0).any():
        raise ValueError("Bad sessions in " + symbol)
    # Yahoo OHLC and dividends are split-normalised even with auto_adjust=False.
    # Return them to the historical number of shares. Momentum uses adjusted close separately.
    split = bars["Stock Splits"].replace(0, 1.0)
    future = split[::-1].cumprod()[::-1] / split
    return pd.DataFrame(
        dict(
            symbol=symbol,
            date=bars.date,
            open=(bars.Open * future).round(2),
            close=(bars.Close * future).round(2),
            adj_close=bars["Adj Close"].round(8),
            dividend=(bars.Dividends * future).round(6),
            split=split,
        )
    )


def filing_rows(symbol, path):
    raw = json.loads(path.read_text())
    if int(raw["cik"]) != ISSUERS[symbol][0]:
        raise ValueError(symbol)
    facts = raw["facts"]["us-gaap"]
    tables = {}
    for col, (tag, unit) in TAGS.items():
        t = pd.DataFrame(facts[tag]["units"][unit])
        t["end"] = pd.to_datetime(t.end)
        t["filed"] = pd.to_datetime(t.filed)
        t = t[
            t.form.isin(["10-Q", "10-K"])
            & (t.end >= "2014-06-30")
            & ((t.filed - t.end).dt.days.between(0, 115))
        ].copy()
        if col != "assets":
            t["start"] = pd.to_datetime(t.start)
            t["days"] = (t.end - t.start).dt.days + 1
        tables[col] = t.sort_values(["filed", "end"])
    output = []
    assets = tables["assets"].drop_duplicates("end", keep="first")
    for row in assets.itertuples():
        if symbol == "SW" and row.end < pd.Timestamp("2024-09-30"):
            continue
        # Both income facts and the asset base must be available in the original filing.
        result = dict(
            symbol=symbol,
            end=row.end,
            filed=row.filed,
            report=row.fp,
            form=row.form,
            accession=row.accn,
            assets=row.val,
            source="reported",
            prior_accession="",
        )
        for col in ("eps", "gp"):
            t = tables[col]
            pair = t[(t.accn == row.accn) & (t.end == row.end)]
            q = pair[pair.days.between(75, 105)]
            if len(q) == 1:
                result[col] = float(q.val.iloc[0])
            elif row.form == "10-K":
                year = pair[pair.days.between(350, 375)]
                if len(year) != 1:
                    raise ValueError(f"{symbol} missing annual value {row.end}")
                ytd = t[
                    (t.start == year.start.iloc[0])
                    & t.days.between(250, 290)
                    & (t.filed < row.filed)
                    & (t.form == "10-Q")
                ]
                if ytd.empty:
                    if row.end.year == 2014:
                        break
                    raise ValueError(f"{symbol} missing Q3 YTD {row.end}")
                result[col] = round(float(year.val.iloc[0] - ytd.val.iloc[0]), 6)
                result["source"] = "FY less 9M"
                result["prior_accession"] = ytd.accn.iloc[0]
            else:
                raise ValueError(f"{symbol} {row.end} missing quarterly {col}")
        if "gp" in result:
            output.append(result)
    return pd.DataFrame(output)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(folder, dest=OUT, until="2026-12-31"):
    import pandas_market_calendars as cal

    dest.mkdir(exist_ok=True, parents=True)
    quotes = []
    reports = []
    calendar = (
        cal.get_calendar("NYSE")
        .valid_days("2014-12-01", pd.Timestamp(until) - pd.Timedelta(days=1))
        .tz_localize(None)
    )
    for key in ISSUERS:
        q = market(key, folder / (key + ".csv"))
        f = filing_rows(key, folder / (key + ".json"))
        expected = calendar if key != "SW" else calendar[calendar >= "2024-07-08"]
        if list(q.date) != list(expected):
            raise ValueError(f"{key} missing or extra bars")
        if not f.end.diff().dt.days.dropna().between(75, 105).all():
            raise ValueError(f"{key} quarter gap")
        quotes.append(q)
        reports.append(f[f.filed < until])
    files = {"prices.csv": pd.concat(quotes), "quarters.csv": pd.concat(reports)}
    for file, frame in files.items():
        frame.to_csv(dest / file, index=False, date_format="%Y-%m-%d")
    info = {
        "until_exclusive": until,
        "issued": "2026-12-31" if until == "2026-12-31" else str(pd.Timestamp.today().date()),
        "hashes": {file: sha(dest / file) for file in files},
        "issuers": {
            s: dict(
                name=v[1],
                sector=v[2],
                cik=v[0],
                prices=f"https://finance.yahoo.com/quote/{s}/history/",
                sec=f"https://data.sec.gov/api/xbrl/companyfacts/CIK{v[0]:010d}.json",
            )
            for s, v in ISSUERS.items()
        },
    }
    (dest / "sources.json").write_text(json.dumps(info, indent=2))
    print(
        "Saved",
        len(files["prices.csv"]),
        "prices and",
        len(files["quarters.csv"]),
        "quarterly records",
    )


def load(folder=OUT):
    manifest = json.loads((folder / "sources.json").read_text())
    if any(sha(folder / f) != h for f, h in manifest["hashes"].items()):
        raise ValueError("Input checksum mismatch")
    p = pd.read_csv(folder / "prices.csv", parse_dates=["date"])
    f = pd.read_csv(folder / "quarters.csv", parse_dates=["end", "filed"], keep_default_na=False)
    if p.duplicated(["date", "symbol"]).any() or f.duplicated(["symbol", "end"]).any():
        raise ValueError("Duplicate input")
    if not (p[["open", "close", "adj_close", "split"]] > 0).all().all() or not (f.assets > 0).all():
        raise ValueError("Invalid input")
    return p, f


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--cache", type=Path, default=ROOT / "cache")
    cli.add_argument("--dest", type=Path, default=OUT)
    cli.add_argument("--until", default="2026-12-31", help="exclusive")
    cli.add_argument("--local", action="store_true")
    a = cli.parse_args()
    if not a.local:
        download(a.cache, a.until)
    build(a.cache, a.dest, a.until)
