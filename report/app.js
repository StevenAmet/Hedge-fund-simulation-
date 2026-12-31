function backtest() {
  if (demo()) return demoTest()
  const [a, b, c, e] = d().summary,
    p = d().phases
  return `${stats()}<div class="cols">${chartCard()}<section class="card">
 ${heading("After costs")}
 <p>The fund ${a.total > b.total ? "beat" : "trailed"} the benchmark by ${money(Math.abs(a.equity - b.equity))} over ${a.months} months. The return gap changes when both accounts pay twice the fee.</p>
 ${line("At 0.10% per trade", pp(a.total - b.total))}${line("At 0.20% per trade", pp(c.total - e.total))}
 ${line("Total dividends", money(a.income))}${line("Filled orders", a.trades)}
 <p class="note">Drawdown measures the fall from the prior daily high. Returns include dividends and simulated trading fees.</p></section></div>
 <section class="card">${heading("Trading cost and position limit tests", downloadBtn("download('scenarios-'+basket,d().summary)"))}
 ${table(
   ["Portfolio", "End value", "Net return", "Annualised", "Max drawdown", "Monthly turnover", "Costs"],
   d().summary.map((x, i) => [
     ["Fund", "Equal weight", "Fund · 2× cost", "Equal · 2× cost", "20% limit", "No 30% limit"][i],
     money(x.equity),
     pc(x.total),
     pc(x.cagr),
     pc(x.dd),
     pc(x.turnover),
     money(x.fees),
   ]),
   "",
   (j) => j === 0,
 )}
 <p class="note">Turnover is the value of purchases and sales divided by starting equity, averaged across months, including the first investment. The uncapped test allows all three votes to go to one stock.</p></section>
 ${
   p.length
     ? `<section class="card">${heading("Six years, two years, two years", tag("PKG basket only"))}${table(
         ["Period", "Dates", "Fund", "Equal weight", "Return gap", "Fund drawdown"],
         [0, 2, 4].map((i) => [
           p[i].phase,
           p[i].start.slice(0, 4) + "–" + p[i].end.slice(0, 4),
           pc(p[i].total),
           pc(p[i + 1].total),
           pp(p[i].total - p[i + 1].total),
           pc(p[i].dd),
         ]),
         "",
         (j) => j === 2,
       )}<p class="note">These are cumulative returns for each period. Positions carry forward. The same rules run throughout. The final block is a retrospective check with a fixed set of surviving companies.</p></section>`
     : msg(
         "One year is a short test.",
         "Switch to the 10-year example to examine the same rules using PKG in place of SW. Comparing the two tests cannot isolate the effect of one stock.",
         "caution",
       )
 }
 <section class="card">${heading("Monthly returns", downloadBtn("download('months-'+basket,d().months)"))}<div style="max-height:405px;overflow:auto">${table(
   ["Month", "End value", "Fund", "Equal weight", "Difference", "Turnover", "Costs"],
   [...d().months]
     .reverse()
     .map((x) => [
       month(x.month),
       money(x.equity),
       pc(x.ret),
       pc(x.equal_ret),
       pp(x.ret - x.equal_ret),
       pc(x.turnover),
       money(x.fees),
     ]),
   "compact",
 )}</div></section>`
}
const tradeRows = () => (showPreview ? d().preview : list())
function orderTotals() {
  const rs = tradeRows(),
    r = row(),
    start = showPreview ? r.cash : r.start_cash,
    buys = sum(rs, (v) => Math.max(0, v.notional)),
    sales = sum(rs, (v) => Math.max(0, -v.notional)),
    fees = sum(rs, (v) => v.fee),
    cash = showPreview ? d().preview_cash : r.opening_cash,
    credits = cash - start + buys - sales + fees
  return { rs, r, start, buys, sales, fees, cash, credits }
}
function orders() {
  const { rs, r, start, buys, sales, fees, cash, credits } = orderTotals()
  const a = rs.find((x) => x.symbol === "D") || rs.find((x) => x.order !== 0) || rs[0]
  const pendingExample = a.order !== 0 ? a : rs.find((v) => v.order !== 0)
  return `${msg(demo() ? "Next opening trade" : dt(rs[0].signal) + " → " + dt(rs[0].fill), demo() ? "Use the last closing price to calculate whole shares. The opening price is the same in this example." : showPreview ? "Order preview from the November close. No December returns enter the results." : "Quantities use the prior close. The simulation reduces quantities at the open if a price gap threatens the cap or cash reserve.")}
 ${d().preview && !showPreview ? '<div><button class="plain" id="preview" onclick="showPreview=true;ix=d().months.length-1;render()">View the 1 Dec 2026 order preview →</button></div>' : ""}
 <section class="card">${heading("Rebalance worksheet", downloadBtn("download('orders-'+basket+'-'+(tradeRows()[0].month||startingName()),tradeRows())"))}
 ${table(
   [
     "Stock",
     "Held",
     "At open",
     "Order",
     "Trade size",
     "Fee",
     "Last close",
     "Target %",
     "Planned",
     "Open price",
   ],
   rs.map((v) => [
     "<b>" + v.symbol + "</b>",
     v.start_qty,
     v.start_qty + v.order,
     `<b class="${tone(v.order)}">${deltaName(v.order)}</b>`,
     money(Math.abs(v.notional)),
     money(v.fee),
     money(v.close),
     pc(v.weight, 0),
     v.requested,
     money(v.open),
   ]),
   "",
   (i) => rs[i].symbol === a.symbol,
 )}
 <p class="note">${a.symbol} · ${money((showPreview ? r.equity : r.start) * a.weight)} ÷ ${money(a.close)} rounds down to ${a.requested} whole shares. ${a.start_qty + a.order !== a.requested ? "The opening check reduced the target to " + (a.start_qty + a.order) + ". " : ""}With ${a.start_qty} shares already held, the change is ${sign(a.order) + a.order}.</p></section>
 <div class="equal"><section class="card">${heading("Cash after orders")}
 ${line("Starting cash", money(start))}${Math.abs(credits) > 0.005 ? line("Opening dividends", money(credits)) : ""}${line("Sales", change(sales))}${line("Purchases", change(-buys))}${line("Costs on " + money(sales + buys), change(-fees), "Order costs")}
 <div class="formula">${labelled("Cash after fees")}<strong>${money(cash)}</strong>At least 10% of opening equity remains in cash.</div>
 <p class="note">Later dividends appear in the month-end review. No orders leave this simulation.</p></section>
 <section class="card">${heading("Check open orders")}
 <p>Enter pending buys as positive shares and sales as negative shares. ${demo() ? pendingExample ? `Try ${sign(pendingExample.order) + pendingExample.order} for ${pendingExample.symbol} to see how a duplicate is avoided.` : "There are no new trades to cover." : "This check leaves the historical replay unchanged."}</p>
 ${table(
   ["Stock", "Needed", "Pending", "Remaining"],
   rs.map((v, i) => [
     v.symbol,
     sign(v.order) + v.order,
     `<input class="pending" aria-label="Pending ${v.symbol}" id="pend${i}" value="0" type="number" step="1" oninput="netChecks()">`,
     `<span id="remain${i}"></span>`,
   ]),
   "compact",
 )}
 <div id="netCheck" class="check" role="status"></div></section></div>`
}
function netChecks() {
  let pause = false,
    pending = false
  tradeRows().forEach((v, i) => {
    const raw = $("pend" + i).value,
      n = Number(raw),
      bad =
        raw === "" ||
        !Number.isInteger(n) ||
        (n !== 0 && (n * v.order <= 0 || Math.abs(n) > Math.abs(v.order)))
    if (bad) pause = true
    if (n) pending = true
    $("remain" + i).textContent = bad
      ? "Check"
      : n === v.order && n !== 0
        ? "Covered"
        : deltaName(v.order - n)
  })
  $("netCheck").innerHTML = pause
    ? msg("Pause", "A pending order conflicts with the plan. Check the statement.", "caution")
    : msg("Check passed", pending ? "Only the remaining quantity is needed." : "No pending orders entered.")
}
function nextReview(r, stock) {
  const dollars = r.equity * Math.min(cap, 0.30)
  const price = stock.end_close
  const shares = Math.floor(dollars / price)
  const delta = shares - stock.end_qty
  const result = delta === 0
    ? `Hold ${shares} shares · No trade`
    : `${deltaName(delta)} ${Math.abs(delta) === 1 ? "share" : "shares"} in the next simulation`
  return `<section class="card">${heading("What happens next?")}
 <p>Suppose D qualifies for value and quality next month. Its two votes give it a ${pc(Math.min(cap, 0.30), 0)} target worth ${money(dollars)}. Each share now costs ${money(price)}.</p>
 <div class="formula">${shares} target shares − ${stock.end_qty} held<strong>${result}</strong>${shares + 1} shares would cost ${money((shares + 1) * price)}, which exceeds the target by ${money((shares + 1) * price - dollars)}.</div>
 <p class="note">The model rounds down to whole shares. Any unspent amount stays in the account. Check pending orders before applying a change.</p></section>`
}
function review() {
  const rs = list(),
    r = row(),
    best = [...rs].sort((a, b) => b.pnl - a.pnl),
    D = rs.find((x) => x.symbol === "D")
  const explain = demo()
    ? nextReview(r, D)
    : `<section class="card">${heading("All months by stock", downloadBtn("download('contributions-'+basket,d().attribution)"))}
 ${table(
   ["Stock", "Months selected", "Price change", "Dividends", "Fees", "Net contribution"],
   [...d().attribution]
     .sort((a, b) => b.pnl - a.pnl)
     .map((x) => [
       x.symbol,
       x.selected + " / " + d().months.length,
       money(x.price_pnl),
       money(x.dividend),
       money(x.fee),
       change(x.pnl),
     ]),
 )}
 <p class="note">${basket === "smurfit" ? "Smurfit Westrock was eligible for all 12 months and did not finish in the top two on any signal. Its zero weight follows the rules." : "The decade study contains Packaging Corp. of America throughout. No SW shares enter this account."}</p></section>`
  return `<div class="stats">${stat("Starting equity", money(r.start), period())}${stat("Net change", money(r.pnl), pc(r.ret, 3) + " after costs", tone(r.pnl), "Monthly net change")}${stat("Ending equity", money(r.equity), demo() ? "One simulated month" : dt(r.end))}${stat("Closing cash", money(r.cash), pc(r.cash / r.equity) + " of equity")}</div>
 ${
   demo()
     ? msg(
         "What drove the change?",
         `A, B and C contributed ${money(sum(rs.slice(0, 3), (v) => v.price_pnl))}. D contributed ${money(D.price_pnl)}. E and F were flat. Trading cost ${money(r.fees)}. No dividends or interest were earned.`,
       )
     : msg(
         "Main contributors",
         best[0].symbol +
           " had the largest net contribution at " +
           money(best[0].pnl) +
           ". " +
           best.at(-1).symbol +
           " had the smallest at " +
           money(best.at(-1).pnl) +
           ".",
       )
 }
 <section class="card">${heading("Monthly profit and loss", downloadBtn("saveMonth()", "Export ledger ↓"))}
 ${table(["Stock", "Net change", "Price P&L", "Dividends", "Fees paid", "Shares", ["Closing price", "Month-end price"], "End holding"], rs.map((v) => [v.symbol, change(v.pnl), change(v.price_pnl), money(v.dividend), money(v.fee), v.end_qty, money(v.end_close), money(v.end_value)]).concat([["Total", change(r.pnl), change(r.market), money(r.dividends), money(r.fees), "—", "—", money(r.equity - r.cash)]]), "", (i) => i === 6)}
 <p class="note">Price P&amp;L equals end holdings less starting holdings, less purchases plus sales. Add income and subtract fees to reconcile the net change.</p></section>
 <div class="equal"><section class="card">${heading("Reconcile every dollar")}
 ${line("Opening account", money(r.start))}${line("Price movement", change(r.market))}${line("Dividends", change(r.dividends))}${line("Trading costs", change(-r.fees))}${line("Closing account", money(r.equity))}
 <p class="note">The closing account equals ${money(r.equity - r.cash)} in shares plus ${money(r.cash)} in cash.</p></section>
 <section class="card">${heading("Check a paper statement")}
 <p>Enter closing cash and shares. The example starts reconciled. Change any one field to test the pause.</p>
 <div class="inputrow">${rs.map((s, i) => `<div class="field"><div><label for="held${i}">${s.symbol} shares</label>${help("Statement shares", s.symbol)}</div><input id="held${i}" type="number" min="0" step="1" value="${s.end_qty}" oninput="reconcile()"></div>`).join("")}<div class="field" style="grid-column:span 2"><div><label for="balance">Cash in USD</label>${help("Cash in USD")}</div><input id="balance" type="number" min="0" step=".01" value="${r.cash.toFixed(2)}" oninput="reconcile()"></div></div>
 <div id="check" role="status" class="check"></div></section></div>
 <div id="afterCheck">${explain}</div>`
}
function reconcile() {
  const balance = $("balance"),
    ok =
      balance.value !== "" &&
      balance.validity.valid &&
      moneyCents(+balance.value) === moneyCents(row().cash) &&
      list().every((s, i) => $("held" + i).value !== "" && +$("held" + i).value === s.end_qty)
  $("check").innerHTML = ok
    ? msg("Reconciled", "All six quantities and cash match.")
    : msg("Pause", "Resolve the difference before the next rebalance.", "caution")
  $("afterCheck").hidden = !ok
}
function modal(title, html) {
  closeHelp()
  $("modalname").textContent = title
  $("modalbody").innerHTML = html
  visibleFrame((bounds) => {
    const dialog = $("dialog")
    if (bounds) {
      // Keep the close button and first table on screen in the tall Streamlit frame.
      const inset = Math.min(64, bounds.height * 0.1)
      dialog.style.inset = `${bounds.top + inset}px 0 auto`
      dialog.style.margin = "0 auto"
      dialog.style.maxHeight = `${bounds.height - 2 * inset}px`
    }
    dialog.showModal()
    dialog.scrollTop = 0
    markTables()
  })
}
$("lesson").onclick = () => {
  const reference = calculateLesson(edits(), 0.3),
    x = reference.stocks,
    a = reference.months[0],
    { buys, sales, start_cash: cash } = a,
    held = x.find((v) => v.symbol === "D").shares,
    next = Math.floor(a.equity * 0.30 / 184)
  modal(
    "Retail investor · " + (fromCash ? "All cash" : "Existing shares"),
    `<h2>The ${amount(capital)} answer key</h2>
 <p>This uses the starting point you chose with the default rankings and 30% limit. Opening the answer key leaves your edits in place.</p>
 <h3>01–04 &nbsp; Divide the account and rank six stocks</h3>
 <p>Split ${amount(capital * 0.9)} across three rules and keep ${amount(capital * 0.1)} in reserve. Each pick gets ${amount(capital * 0.15)}. Momentum picks A and D, value picks B and D, and quality picks C and D.</p>
 ${table(
   ["Stock", "Momentum", "Yield", "Profit / assets", "Votes", "Target"],
   x.map((v) => [v.symbol, pc(v.momentum, 0), pc(v.value, 0), pc(v.quality, 0), v.votes, pc(v.target, 0)]),
   "compact",
   (i) => i === 3,
 )}
 <h3>05–06 &nbsp; Limit overlap and test the downside</h3><p>D gets three votes worth ${amount(capital * 0.45)}. The 30% limit caps it at ${amount(capital * 0.30)}, leaving a cash target of ${amount(capital * 0.25)}. A 20% fall in D costs ${amount(capital * 0.06)} after the cap, down from ${amount(capital * 0.09)}.</p>
 <h3>07 &nbsp; Simulate whole-share orders</h3>
 ${table(
   ["Stock", "Held", ["Target", "Target shares"], "Change", "Fee", "Price P&L"],
   x.map((v) => [v.symbol, v.held, v.shares, deltaName(v.order), money(v.fee), change(v.price_pnl)]),
   "compact",
   (i) => i === 3,
 )}
 <p>${amount(cash)} starting cash + ${usd(sales)} sales − ${usd(buys)} purchases − ${money(a.fees)} fees = ${money(a.cash)} left in cash.</p>
 <h3>08 &nbsp; Review the month</h3>
 <p>Prices contributed ${money(a.market)}. After fees the result was ${money(a.pnl)}. Two votes next month give D a ${money(a.equity * 0.30)} target. At $184 per share that buys ${next} whole shares. You hold ${held}. The simulated order is <b>${deltaName(next - held)}</b>.</p>
 ${msg("Closing equity", money(a.equity) + " from " + amount(capital) + ", with no dividends or interest.")}
 <div class="bottom"><button class="action" onclick="$('dialog').close();$('basket').value=basket='demo';ix=0;cap=0.3;inputs=edits();go(0)">Restart the example →</button></div>`,
  )
}
$("method").onclick = () =>
  modal(
    "Data & method",
    `<h2>How to read this simulation</h2>
 <p>This retail adaptation of Matt Dancho’s eight-step example for Quant Science uses a personal account. Set your balance in Mandate. Start with sample holdings rounded down to whole shares or keep the entire deposit in cash. There is no leverage, short selling or outside capital. The A–F example uses hypothetical prices. A, B, C and D move +4%, −2%, +1% and −8% in the worked month. E and F are assumed flat for the benchmark and edits. The worksheet resets on reload.</p>
 <h3>Optional historical examples</h3>
 <p>Apple, Microsoft, Coca-Cola, Johnson &amp; Johnson and Home Depot are common to both examples. <a target="_blank" rel="noopener" href="https://www.smurfitwestrock.com/newsroom/press-releases/2024/smurfit-westrock-makes-its-debut-in-new-york-and-london">Smurfit Westrock</a> began NYSE trading in July 2024. The first SW signal waits for four complete post-combination quarters. Packaging Corp. of America replaces it for the separate 2016–25 test.</p>
 <p>Month-end decisions use adjusted closing prices from <a target="_blank" rel="noopener" href="https://finance.yahoo.com/">Yahoo Finance</a> for momentum. Earnings and gross profit use the latest four quarters from original <a target="_blank" rel="noopener" href="https://www.sec.gov/search-filings/edgar-application-programming-interfaces">SEC filings</a> dated strictly before the signal. Fourth-quarter figures may be derived by subtracting nine months from the full year, which approximates EPS. Ties are settled by ticker.</p>
 <h3>What is included</h3><p>Whole shares, simulated next-open fills, splits, fees and dividends credited on ex-dates. Cash earns zero. The stock cap applies before costs and the cash floor after costs at rebalance. Market movements can change both percentages. A simulated fill at the opening price after a gap check is an idealisation.</p>
 <h3>What this cannot establish</h3><p>Both baskets were chosen retrospectively from surviving companies. No delisted-stock reconstruction, spread, price impact, tax or FX costs are included. Historical vendor data can change. All figures are in US dollars. No broker connection, no outside capital and no investment advice.</p>`,
  )
