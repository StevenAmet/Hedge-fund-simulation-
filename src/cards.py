"""Display-only components. Inputs and navigation are native Streamlit widgets."""

from html import escape

import streamlit as st

HELP = {
    "Stock": "A through F are fictional companies. The letters identify the same stocks throughout.",
    "Rank": "The top two scores win one vote each. Ties are settled alphabetically.",
    "12 months ago": "Adjusted share price at month end a year earlier.",
    "1 month ago": "Adjusted price at the previous month end. This skips the latest month.",
    "Momentum": "Divide the adjusted price one month ago by the price twelve months ago and subtract one.",
    "Trailing EPS": "Earnings per share over the latest four published quarters, in dollars.",
    "Share price": "The fixed price per share used to value the starting holdings and fill orders.",
    "Earnings yield": "Divide earnings per share from the last four reported quarters by the closing price.",
    "Gross profit": "Four quarters of sales less cost of goods sold, in millions of dollars.",
    "Total assets": "Most recent reported company assets, in millions of dollars.",
    "Profit / assets": "Divide four quarters of gross profit by the latest total assets.",
    "Votes": "One vote is worth 15% of the account before the stock limit.",
    "Combined": "Allocation from all three rankings before the position limit.",
    "Target": "The smaller of the combined weight and the position limit. Excess goes to cash.",
    "Target USD": "Target percentage times the opening account balance before rounding.",
    "Portfolio": "Equal weight targets 15% for each stock. The fund uses the rankings.",
    "Fee rate": "Percentage charged on every purchase and sale.",
    "Turnover": "Total dollars bought and sold divided by opening account value.",
    "Fees": "Simulated costs rounded to the nearest cent for each order.",
    "Net return": "The change in account value after fees divided by starting value.",
    "End value": "Whole shares at the end of the month plus uninvested cash after fees.",
    "Held": "Whole shares owned before this rebalance.",
    "Shares": "Whole shares after rounding and checking the cash reserve.",
    "Order": "Change required to reach the new quantity from the opening holding.",
    "Trade size": "Number of shares bought or sold times the opening price.",
    "Price P&L": "Profit or loss from the price move, before trading costs.",
    "Net change": "Price gain or loss less the trading costs.",
    "End holding": "Number of shares held times the closing price after the month's move.",
}


def usd(value):
    return f"{'-' if value < 0 else ''}${abs(value):,.2f}"


def order(delta):
    return "Hold" if not delta else f"{'Buy' if delta > 0 else 'Sell'} {abs(int(delta))}"


def table(headings, rows, highlight=()):
    """Small tables have keyboard and touch explanations, without an embedded script."""
    headers = "".join(
        f'<th scope="col">{escape(h)} <button type="button" aria-label="Explain {escape(h)}" '
        f'aria-description="{escape(HELP[h])}">?</button><span role="tooltip">{escape(HELP[h])}</span></th>'
        for h in headings
    )
    body = []
    for i, row in enumerate(rows):
        cells = "".join(f"<td>{escape(str(value))}</td>" for value in row)
        body.append(f'<tr class="{"pick" if i in highlight else ""}">{cells}</tr>')
    st.html(
        f'<div class="hf-grid"><div><table><thead><tr>{headers}</tr></thead>'
        f"<tbody>{''.join(body)}</tbody></table></div></div>"
    )


def metrics(items):
    for col, (label, amount, hint) in zip(st.columns(len(items)), items):
        col.metric(label, usd(amount), help=hint, border=True)


def label_usd(value):
    """Show cents whenever they affect the displayed amount."""
    return usd(value).removesuffix(".00")


def budget(capital):
    sleeve = label_usd(capital * 0.30)
    st.html(f"""<div class="hf-budget"><small>STRATEGY BUDGET · USD</small>
        <strong>{label_usd(capital)}</strong>
        <div class="hf-bar"><i></i><i></i><i></i><i></i></div>
        <div class="hf-parts"><span>Momentum <b>{sleeve}</b></span>
        <span>Value <b>{sleeve}</b></span><span>Quality <b>{sleeve}</b></span>
        <span>Cash reserve <b>{label_usd(capital * 0.10)}</b></span></div>
        <p>Each strategy picks two stocks at 15% each ({label_usd(capital * 0.15)}) before the position limit. Money left after rounding down to whole shares stays in cash.</p></div>""")
    st.caption(
        "One fictional month · Six stocks · Whole shares only. The next steps let you change past prices, earnings and profitability."
    )
