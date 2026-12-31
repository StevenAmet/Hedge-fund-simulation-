"""One editable retail month. All state is per Streamlit session."""

import streamlit as st

from .cards import HELP, budget, label_usd, metrics, order, table, usd
from .engine import FACTORS, RETAIL_CAPITAL, reconcile
from .example import balance_cents, example_inputs, simulate_month, tutorial

STEPS = ("Mandate", "Momentum", "Value", "Quality", "Combine", "Backtest", "Orders", "Review")
MENU = [f"{i:02} · {step}" for i, step in enumerate(STEPS, 1)]
TITLES = (
    "Your {} portfolio",
    "Rank price momentum",
    "Find value in earnings",
    "Measure business quality",
    "Combine the strategies",
    "Test the portfolio",
    "Calculate the orders",
    "Review the results",
)
FACTS = (
    ("Momentum", "p12", "12 months ago", "p1", "1 month ago"),
    ("Earnings yield", "eps", "Trailing EPS", "close", "Share price"),
    ("Profit / assets", "gp", "Gross profit", "assets", "Total assets"),
)


def go(index):
    st.session_state.step = MENU[index % len(MENU)]


def balance_control():
    raw = st.text_input(
        "Starting balance (USD)",
        value=str(RETAIL_CAPITAL),
        key="starting_balance",
        placeholder="e.g. 5,000.50",
        help="Enter an amount such as 5000, $5,000.50 or 5k. Changing the balance resizes the sample share counts and clears order checks. Your scores and position limit stay the same.",
    )
    try:
        cents = balance_cents(raw)
    except ValueError as exc:
        st.error(str(exc))
        return None
    if cents != st.session_state.get("last_cents"):
        st.session_state.last_cents = cents
        st.session_state.balance_revision = st.session_state.get("balance_revision", 0) + 1
        for key in list(st.session_state):
            if key.startswith("sim_") and "_account_" in key:
                del st.session_state[key]
    return cents / 100


def widget(name):
    if name.startswith(("held_", "pending_", "check_", "cash_")):
        name = f"account_{st.session_state.balance_revision}_{name}"
    return f"sim_{st.session_state.get('revision', 0)}_{name}"


def reset():
    # Mount new controls so a mobile browser cannot resend pre-reset field values.
    st.session_state.revision = st.session_state.get("revision", 0) + 1
    for key in list(st.session_state):
        if key.startswith("sim_"):
            del st.session_state[key]


def inputs(cash, capital):
    """Use edits from previous steps even while their widgets are hidden."""
    frame = example_inputs(start_in_cash=cash, capital=capital)
    for field in ("held", "p1", "p12", "eps", "gp", "assets"):
        if field == "held" and cash:
            continue
        if field != "held":
            frame[field] = frame[field].astype(float)
        for symbol in frame.index:
            key = widget(f"{field}_{symbol}")
            if key in st.session_state:
                frame.at[symbol, field] = st.session_state[key]
    return frame


def mandate(data, cash, capital):
    left, right = st.columns([1.35, 1], gap="medium")
    with left, st.container(border=True):
        st.subheader(
            "Starting holdings",
            anchor=False,
            help="The example starts with 20% in A, 10% in B, 10% in C and 40% in D, rounded down to whole shares. Any unspent amount remains in cash. Edit the quantities to try a different mix.",
        )
        if cash:
            st.write(
                f"You start with **{label_usd(capital)} in cash** and no shares. Switch to Existing shares to enter quantities or go to Momentum to edit a price."
            )
        else:
            st.caption(
                "Set your balance first, then edit whole shares. Changing the balance resets these quantities."
            )
            cols = st.columns(2, wrap=False)
            for i, (s, r) in enumerate(data.iterrows()):
                cols[i % 2].number_input(
                    f"{s} shares · ${r.close:,.0f}",
                    0,
                    None,
                    int(r.held),
                    1,
                    key=widget(f"held_{s}"),
                    persist_state="session",
                    help=f"Stock {s} is priced at {usd(r.close)}. You currently hold {usd(r.close * r.held)}. Enter 0 for no shares.",
                )
        invested = (data.close * data.held).sum()
        if invested <= capital:
            st.html(
                f'<div class="hf-cash"><span>Shares <b>{usd(invested)}</b></span>'
                f"<span>Cash left <b>{usd(capital - invested)}</b></span></div>"
            )
    with right:
        budget(capital)


def factor(ledger, i, capital):
    field = FACTORS[i]
    title, a, first, b, second = FACTS[i]
    ordered = ledger.sort_values(field + "_rank")
    x, y = st.columns([1, 1.35], gap="medium")
    with x, st.container(border=True):
        st.subheader("Edit the inputs", anchor=False, help=HELP[title])
        s = st.selectbox(
            "Stock to edit",
            list(ledger.index),
            index=i,
            key=widget(f"stock_{field}"),
            persist_state="session",
            required=True,
            help="Choose A to F. Your other inputs stay in place as you move between stocks.",
        )
        r = ledger.loc[s]
        for col, label in ((a, first), (b, second)):
            if col == "close":
                st.caption(f"Fixed share price · {usd(r.close)}")
                continue
            units = "$m" if i == 2 else "$"
            st.number_input(
                f"{label} ({units})",
                0.01 if col in ("p1", "p12", "assets") else -100_000.0,
                100_000.0,
                float(r[col]),
                0.25 if i == 1 else 1.0,
                key=widget(f"{col}_{s}"),
                persist_state="session",
                help=HELP[label],
            )
        st.metric(f"{s} · {title}", f"{r[field]:.2%}", help=HELP[title])
        st.caption(HELP[title])
    with y, st.container(border=True):
        one, two = ordered.index[:2]
        st.subheader(f"{one} and {two} take the top two places", anchor=False, help=HELP["Rank"])
        st.write(
            f"Each receives a 15% allocation of **{usd(0.15 * capital)}** before the position limit."
        )

        def fmt(v):
            return f"${v:,.2f}m" if i == 2 else usd(v)

        table(
            ["Rank", "Stock", title, first, second],
            [
                (int(r[field + "_rank"]), s, f"{r[field]:.2%}", fmt(r[a]), fmt(r[b]))
                for s, r in ordered.iterrows()
            ],
            (0, 1),
        )
        st.caption(
            (
                "Change a past price to see how the ranking changes.",
                "Try setting B’s trailing earnings per share to $2. Its yield falls to 4% at the fixed $50 share price.",
                "A company with less gross profit can rank higher if it uses fewer assets.",
            )[i]
        )


def combine(ledger, cap, capital):
    left, right = st.columns(2, gap="medium")
    with left, st.container(border=True):
        st.slider(
            "Position limit (%)",
            15,
            30,
            30,
            5,
            key=widget("cap"),
            persist_state="session",
            help="Limit any one stock to this share of the account. The limit also applies to the orders and review.",
        )
        cash = 1 - ledger.target.sum()
        st.metric(
            "Cash target",
            usd(capital * cash),
            help="This includes the original 10% reserve and the excess from overlapping selections, before fees and whole-share rounding.",
        )
        st.caption(f"{cash:.0%} stays in cash. Each stock can receive up to {usd(capital * cap)}.")
    with right, st.container(border=True):
        stock = st.selectbox(
            "Stock to stress",
            list(ledger.index),
            index=3,
            key=widget("shock"),
            required=True,
            help="Only this stock falls. The stress test leaves the simulated month unchanged.",
        )
        shock = (
            st.slider(
                "Price drop (%)",
                5,
                50,
                20,
                5,
                key=widget("drop"),
                help="Percentage fall applied to the selected stock, holding all others flat.",
            )
            / 100
        )
        r = ledger.loc[stock]
        st.write(f"Loss before the limit **{usd(r.raw * capital * shock)}**")
        st.write(
            f"Loss after the limit **{usd(r.target * capital * shock)}** ({shock * r.target:.1%} of the account)"
        )
    st.subheader("Where the strategies overlap", anchor=False, help=HELP["Votes"])
    table(
        [
            "Stock",
            "Votes",
            "Combined",
            "Target",
            "Target USD",
            "Momentum",
            "Earnings yield",
            "Profit / assets",
        ],
        [
            (
                s,
                int(r.votes),
                f"{r.raw:.0%}",
                f"{r.target:.0%}",
                usd(capital * r.target),
                *["15%" if r[k + "_rank"] <= 2 else "—" for k in FACTORS],
            )
            for s, r in ledger.iterrows()
        ],
        [i for i, w in enumerate(ledger.raw) if w > cap],
    )
    st.caption(
        "A 15% entry marks a top-two pick for that strategy. Highlighted rows reached the position limit with money left over."
    )


def backtest(data, cap, capital):
    rows, values = [], []
    for fee in (10, 20):
        for equal in (False, True):
            ledger, result = simulate_month(data, cap, capital=capital, equal=equal, fee_bps=fee)
            traded = (ledger.order.abs() * ledger.close).sum()
            values.append(result["final"])
            if equal and fee == 10:
                benchmark_d = int(ledger.at["D", "shares"])
            rows.append(
                (
                    "Equal weight" if equal else "Fund",
                    f"{fee / 100:.2f}%",
                    f"{result['final'] / capital - 1:.3%}",
                    usd(result["final"]),
                    f"{traded / capital:.1%}",
                    usd(result["fees"]),
                )
            )
    fund, benchmark = values[:2]
    metrics(
        [
            ("Fund", fund, "Account after rankings, position limit and fees."),
            (
                "Equal weight",
                benchmark,
                "Target 15% in each stock with the same opening holdings and fee rate.",
            ),
            (
                "Difference",
                fund - benchmark,
                "Fund less equal weight. A negative amount means the fund finished behind.",
            ),
        ]
    )
    st.subheader("What if trading costs double?", anchor=False, help=HELP["Fee rate"])
    table(["Portfolio", "Fee rate", "Net return", "End value", "Turnover", "Fees"], rows)
    st.write(
        f"The benchmark targets {usd(0.15 * capital)} per stock. At $200 per share it holds {benchmark_d} shares of D after cash checks, leaving {usd(0.15 * capital - 200 * benchmark_d)} of that allocation in cash."
    )
    st.caption(
        "This is one hypothetical month. A moves +4%, B −2%, C +1% and D −8%. E and F stay flat. Neither account earns dividends or interest."
    )


def orders(ledger, totals, capital):
    st.subheader("Rebalance worksheet", anchor=False, help=HELP["Order"])
    table(
        ["Stock", "Held", "Shares", "Order", "Trade size", "Fees", "Share price"],
        [
            (
                s,
                int(r.held),
                int(r.shares),
                order(r.order),
                usd(abs(r.order * r.close)),
                usd(r.fee),
                usd(r.close),
            )
            for s, r in ledger.iterrows()
        ],
    )
    r = ledger.loc["D"]
    st.caption(
        f"D’s target of {usd(r.target * capital)} at {usd(r.close)} per share gives {int(r.shares)} whole shares after cash checks. You held {int(r.held)}."
    )
    left, right = st.columns(2, gap="medium")
    with left, st.container(border=True):
        cash = capital - (ledger.held * ledger.close).sum()
        traded = ledger.order * ledger.close
        st.metric(
            "Cash after fees",
            usd(totals["cash"]),
            help="Starting cash plus sales, less purchases and fees. At least 10% of equity must remain in cash after trading.",
        )
        st.write(
            f"**{usd(cash)}** starting cash + {usd(-traded.clip(upper=0).sum())} sales − {usd(traded.clip(lower=0).sum())} purchases − {usd(totals['fees'])} fees."
        )
        st.download_button(
            "Export orders",
            ledger[["held", "target", "shares", "order", "close", "fee"]].to_csv(
                index_label="stock"
            ),
            "paper-orders.csv",
            "text/csv",
            on_click="ignore",
        )
    with right, st.container(border=True):
        st.subheader(
            "Check pending orders",
            anchor=False,
            help="Positive is a pending buy and negative is a pending sale. This check prevents duplicate orders. It does not change the simulated fills.",
        )
        st.caption("Enter pending buys as positive shares and sales as negative shares.")
        columns = st.columns(2, wrap=False)
        remaining = []
        bad = []
        for i, (s, r) in enumerate(ledger.iterrows()):
            n = columns[i % 2].number_input(
                f"Pending {s}",
                value=0,
                step=1,
                help=f"Planned change for {s} is {int(r.order):+} shares.",
                key=widget(f"pending_{s}"),
            )
            if n and (n * r.order <= 0 or abs(n) > abs(r.order)):
                bad.append(s)
            elif r.order or n:
                remaining.append(f"{s} · " + ("Covered" if n == r.order else order(r.order - n)))
        if bad:
            st.warning("Pause. Check conflicting orders for " + ", ".join(bad) + ".")
        else:
            st.success(
                "Remaining orders  \n" + "  \n".join(remaining)
                if remaining
                else "No trades needed."
            )


def review(ledger, totals, cap, capital):
    final = totals["final"]
    net = ledger.pnl - ledger.fee
    metrics(
        [
            ("Net change", final - capital, HELP["Net change"]),
            ("Ending equity", final, HELP["End value"]),
            (
                "Closing cash",
                totals["cash"],
                "Uninvested cash after orders and fees. Cash earns no interest in this exercise.",
            ),
        ]
    )
    st.write(
        f"A, B and C contributed **{usd(ledger.pnl.iloc[:3].sum())}** together. D contributed **{usd(ledger.pnl.loc['D'])}**. E and F were flat. Fees were **{usd(totals['fees'])}**."
    )
    table(
        ["Stock", "Net change", "Price P&L", "Fees", "Shares", "End holding"],
        [
            (s, usd(net[s]), usd(r.pnl), usd(r.fee), int(r.shares), usd(r.shares * r.close + r.pnl))
            for s, r in ledger.iterrows()
        ],
    )
    st.write(
        f"**{usd(final - totals['cash'])}** in shares plus **{usd(totals['cash'])}** in cash equals **{usd(final)}**. The account returned **{final / capital - 1:.3%}** after fees."
    )
    st.download_button(
        "Export ledger",
        ledger.assign(net_change=net).to_csv(index_label="stock"),
        "paper-ledger.csv",
        "text/csv",
        on_click="ignore",
    )
    with st.container(border=True):
        st.subheader(
            "Check a paper statement",
            anchor=False,
            help="Change a share count or closing cash to see what happens if the statement disagrees with the model.",
        )
        expected = {**ledger.shares.to_dict(), "cash": totals["cash"]}
        entered = {}
        cols = st.columns(2, wrap=False)
        for i, (s, n) in enumerate(ledger.shares.items()):
            entered[s] = cols[i % 2].number_input(
                f"{s} shares",
                0,
                value=int(n),
                step=1,
                help=f"Expected closing quantity for {s} is {n}.",
                key=widget(f"check_{s}_{n}"),
            )
        entered["cash"] = st.number_input(
            "Closing cash in USD",
            0.0,
            value=float(expected["cash"]),
            step=0.01,
            help="The statement balance must agree to the cent.",
            key=widget(f"cash_{expected['cash']}"),
        )
        if reconcile(expected, entered):
            st.success("Reconciled. All six share counts and the cash balance match.")
            target = cap * final
            shares = totals["next_D"] + ledger.at["D", "shares"]
            result = order(totals["next_D"])
            st.markdown("**What happens next?**")
            st.write(
                f"Suppose D receives two votes next month. Its {cap:.0%} limit gives it {usd(target)}. At $184 a share, {shares} whole shares fit. One more would cost {usd((shares + 1) * 184 - target)} over the limit. The simulated order is **{result}**."
            )
        else:
            st.warning("Pause. Resolve the difference before the next rebalance.")


def walkthrough():
    st.html("""<div class="hf-banner"><div><span class="hf-icon" aria-hidden="true">↗</span>
      <b>Hedge Fund Simulation</b></div><span>Paper only</span></div>""")
    with st.container(key="controls"):
        amount_col, step_col, start_col = st.columns([1, 1, 1.25], gap="medium")
        with amount_col:
            capital = balance_control()
        selected = step_col.selectbox(
            "Step",
            MENU,
            key="step",
            required=True,
            filter_mode=None,
            help="Choose one of eight steps, or use Next below. Your inputs carry through to the review.",
        )
        opening = start_col.segmented_control(
            "Starting point",
            ["Existing shares", "All cash"],
            default="Existing shares",
            key="start",
            required=True,
            width="stretch",
            help="Existing shares lets you enter current holdings. All cash starts with your entire deposit and no shares. Switching back restores your quantities.",
        )
    if capital is None:
        return None
    step = MENU.index(selected)
    cash = opening == "All cash"
    cap = st.session_state.get(widget("cap"), 30) / 100
    data = inputs(cash, capital)
    st.html(
        f'<div class="hf-title"><small>STEP {step + 1:02} / 08 &nbsp; · &nbsp; RETAIL INVESTOR</small><h1>{TITLES[step].format(label_usd(capital))}</h1></div>'
    )
    if step == 0:
        mandate(data, cash, capital)
    try:
        ledger, totals = simulate_month(data, cap, capital=capital)
    except ValueError as exc:
        st.error(str(exc))
        if step:
            st.button("Edit starting holdings", on_click=go, args=(0,), type="primary")
        st.button("Reset inputs", on_click=reset)
        return
    if not ledger.shares.any() and step in (0, 7):
        st.info(
            "No whole shares fit the current targets. Unused money stays in cash. You can try another balance above."
        )
    if 1 <= step <= 3:
        factor(ledger, step - 1, capital)
    elif step == 4:
        combine(ledger, cap, capital)
    elif step == 5:
        backtest(data, cap, capital)
    elif step == 6:
        orders(ledger, totals, capital)
    elif step == 7:
        review(ledger, totals, cap, capital)
    with st.container(horizontal=True, horizontal_alignment="right", key="paging"):
        if step:
            st.button("Back", on_click=go, args=(step - 1,))
        st.button(
            "Next · " + STEPS[step + 1] if step < 7 else "Return to mandate",
            type="primary",
            on_click=go,
            args=(step + 1,),
        )
    with st.expander("Answer key · Default rankings"):
        sample, answer = tutorial(start_in_cash=cash, capital=capital)
        st.write(
            f"This uses **{label_usd(capital)}** with the **{opening}** preset, default rankings and a 30% limit. It leaves your edits in place."
        )
        st.write(
            f"Momentum selects A and D, value selects B and D, and quality selects C and D. The cap reduces D from {usd(0.45 * capital)} to {usd(0.30 * capital)}. Cash starts with a target of {usd(0.25 * capital)} before fees and whole-share rounding."
        )
        counts = ", ".join(f"{s} {n}" for s, n in sample.shares.items())
        st.write(f"**Shares after trading** · {counts}")
        st.write(
            f"Price changes contribute **{usd(sample.pnl.sum())}**. Fees are **{usd(answer['fees'])}** and cash after orders is **{usd(answer['cash'])}**. The account closes at **{usd(answer['final'])}**."
        )
    with st.expander("Data and method"):
        st.write(
            "The six stocks are fictional. The example uses adjusted past prices, four reported quarters of earnings and gross profit, and the most recent asset values. Each strategy picks the two highest scores. Ties go in alphabetical order."
        )
        st.write(
            "Orders use whole shares at the last close, assuming the same price at the next open. Fees are 0.10% of each trade. The account uses no borrowing, short sales, tax, interest or dividends."
        )
        st.caption(
            "Adapted from Matt Dancho’s eight-step example for Quant Science. Software and research by Steven Amet."
        )
    st.button(
        "Reset inputs",
        on_click=reset,
        help="Keep this balance and starting point. Restore the sample quantities, prices, earnings and 30% limit.",
    )
    return capital
