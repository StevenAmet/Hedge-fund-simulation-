// An editable, one-month portfolio. The only assumed returns are 0% on E and F.
const demo = () => basket === "demo"
let capital = source.capital
let fromCash = false
const startingName = () => fromCash ? "all-cash" : "existing-shares"
const initialStocks = () => source.lesson.map((stock, i) => ({
  ...stock,
  held: fromCash || !source.openingPct[i] ? 0
    : Math.floor(Math.round(capital * 100) / (10000 * stock.close / source.openingPct[i])),
}))
const edits = () => initialStocks().map((x) => ({ ...x, gp: x.gp * 1e6, assets: x.assets * 1e6 }))

// Changing how the account starts preserves the edited scores and position limit.
function setOpening(allCash) {
  fromCash = allCash
  const opening = initialStocks()
  inputs.forEach((v, i) => (v.held = opening[i].held))
  render()
}
let inputs = edits()
inputs.forEach((v) => (names[v.symbol] = "Stock " + v.symbol))
const moneyCents = (x) => Math.round(x * 100)
const deltaName = (q) => (q === 0 ? "Hold" : (q > 0 ? "Buy " : "Sell ") + Math.abs(q))
function changeBalance(value) {
  const match = /^\$? *([0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(\.[0-9]{1,2})? *([kK]?)$/.exec(value.trim())
  const cents = match && Number(match[1].replaceAll(",", "") + (match[2] || ".00").slice(1).padEnd(2, "0")) * (match[3] ? 1000 : 1)
  if (!Number.isSafeInteger(cents) || cents < 1 || cents > source.maxCents) {
    $("capitalWarn").textContent = "Enter a positive USD balance to the nearest cent, such as 5000 or 5k."
    return
  }
  capital = cents / 100
  setOpening(fromCash)
}
function lessonSimulation() {
  source.demo = calculateLesson(inputs, cap)
}
function calculateLesson(positions, positionLimit) {
  const openingCash = moneyCents(capital - sum(positions, s => s.held * s.close)) / 100
  const ranked = positions.map((x) => ({
    ...x,
    momentum: x.p1 / x.p12 - 1,
    value: x.eps / x.close,
    quality: x.gp / x.assets,
    votes: 0,
  }))
  for (const factor of labels) {
    ;[...ranked]
      .sort((a, b) => b[factor] - a[factor] || a.symbol.localeCompare(b.symbol))
      .forEach((v, i) => {
        v[factor + "_rank"] = i + 1
        if (i < 2) v.votes++
      })
  }
  for (const v of ranked) v.raw = v.votes * 0.15
  const ret = [0.04, -0.02, 0.01, -0.08, 0, 0]
  function run(limit, bps, equal = false) {
    const rs = ranked.map((s, i) => {
      const weight = equal ? 0.15 : Math.min(s.raw, limit)
      const requested = Math.floor((capital * weight) / s.close + 1e-8)
      return {
        ...s,
        open: s.close,
        weight,
        target: weight,
        start_qty: s.held,
        start_value: s.close * s.held,
        requested,
        end_qty: requested,
        end_close: s.close * (1 + ret[i]),
        dividend: 0,
      }
    })
    let cash, fee
    for (;;) {
      for (const v of rs) {
        v.order = v.end_qty - v.held
        v.notional = v.order * v.open
        v.fee = Math.round((Math.abs(v.notional) * bps) / 100) / 100
      }
      fee = moneyCents(sum(rs, (x) => x.fee)) / 100
      cash = moneyCents(openingCash - sum(rs, (x) => x.notional) - fee) / 100
      const gap = (moneyCents(capital) - moneyCents(fee) - 10 * moneyCents(cash)) / 1000
      if (gap <= 0) break
      const over = (x) => x.end_qty * x.open - x.weight * (capital - fee)
      if (gap > 20 * Math.max(...rs.map(v => v.open))) {
        const cuts = rs.map(v => Math.floor(Math.max(0, over(v)) / (2 * v.open)))
        const trimmed = cuts.reduce((t, n, i) => t + rs[i].open * n, 0)
        if (trimmed > 0 && trimmed < gap) {
          rs.forEach((v, i) => (v.end_qty -= cuts[i]))
          continue
        }
      }
      const cut = rs.filter((x) => x.end_qty > 0).sort((a, b) => over(b) - over(a))[0]
      cut.end_qty--
    }
    for (const v of rs) {
      v.shares = v.end_qty
      v.end_value = moneyCents(v.end_qty * v.end_close) / 100
      v.price_pnl = moneyCents(v.end_value - v.start_value - v.notional) / 100
      v.pnl = moneyCents(v.price_pnl - v.fee) / 100
      v.post_weight = (v.shares * v.open) / (capital - fee)
    }
    const market = sum(rs, (v) => v.price_pnl),
      equity = moneyCents(capital + market - fee) / 100
    const summary = {
      start: capital,
      start_cash: openingCash,
      cash,
      opening_cash: cash,
      post_cash: cash / (capital - fee),
      fees: fee,
      market,
      dividends: 0,
      buys: sum(rs, (v) => Math.max(0, v.notional)),
      sales: sum(rs, (v) => Math.max(0, -v.notional)),
      equity,
      pnl: moneyCents(equity - capital) / 100,
      ret: equity / capital - 1,
      turnover: sum(rs, (v) => Math.abs(v.notional)) / capital,
    }
    return { rs, summary }
  }
  const a = run(positionLimit, 10),
    b = run(0.3, 10, true)
  a.summary.equal_ret = b.summary.ret
  a.summary.equal_equity = b.summary.equity
  return {
    symbols: ranked.map((x) => x.symbol),
    months: [a.summary],
    benchmarkD: b.rs.find(v => v.symbol === "D").shares,
    stocks: a.rs,
    summary: [a.summary, b.summary, run(positionLimit, 20).summary, run(0.3, 20, true).summary],
  }
}
function resetExample() {
  inputs = edits()
  cap = 0.3
  loss = 0.2
  render()
}
function editNumber(field, v, value) {
  const x = Number(value)
  if (!Number.isFinite(x) || value.trim() === "" || Math.abs(x) > 1e5 || (field === "p1" && x <= 0)) {
    $("editWarn").textContent = "Enter a valid figure within the limit. Prices must be positive."
    return
  }
  inputs.find((r) => r.symbol === v)[field] = field === "gp" ? x * 1e6 : x
  render()
}
function editCard(i, s) {
  const field = ["p1", "eps", "gp"][i],
    title = ["Adjusted price one month ago", "Trailing EPS in USD", "Gross profit in USD millions"][i]
  return `<form class="editor" onsubmit="event.preventDefault();editNumber('${field}','${s.symbol}',$('newInput').value)">
 <div class="field"><div><label for="newInput">${title}</label>${help(title)}</div><div class="inline"><input type="number" step="any" id="newInput" value="${s[field] / (i === 2 ? 1e6 : 1)}"><button class="action">Apply</button></div></div>
 <div class="bad" role="alert" id="editWarn"></div></form>`
}
const glyphs = [
  '<path d="M3 19 10 12l5 3 10-10M18 5h7v7"/>',
  '<circle cx="14" cy="14" r="11"/><path d="M17 9h-5a2.5 2.5 0 0 0 0 5h4a2.5 2.5 0 0 1 0 5h-6m4-13v3m0 10v3"/>',
  '<path d="M14 2 4 6v8q1 7 10 12 9-5 10-12V6zM9 14l4 4 6-8"/>',
]
function startExample() {
  const rules = [
    "Which prices rose most from 12 months ago to one month ago?",
    "Which stocks earned the most per dollar of share price?",
    "Which companies earned the most gross profit per dollar of assets?",
  ]
  return `<div class="cols"><section class="card overview">${heading("One account, three strategies", tag("Monthly rebalance"))}
 <p>Manage your own paper account using six fictional stocks. Can these rules beat an equal split after fees? Select a strategy to see its picks or tap a <b>?</b> for help.</p>
 ${rules.map((r, i) => `<div class="rulebtn"><span class="icon"><svg width="26" height="26" viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${glyphs[i]}</svg></span><span><button class="rule-link" onclick="go(${i + 1})">${steps[i + 1]}</button>${help(steps[i + 1])}<small>${r}</small></span><span aria-hidden="true" class="terr">→</span></div>`).join("")}</section>
 <section class="card dark"><div class="eyebrow">${labelled("Starting paper account · USD", "Starting paper account")}</div>
 <div class="hero-value">${amount(capital)}</div>
 <form class="balance-edit" onsubmit="event.preventDefault();changeBalance($('capitalInput').value)">
 <div><label for="capitalInput">Starting balance (USD)</label>${help("Starting balance")}</div>
 <div class="inline"><input id="capitalInput" inputmode="decimal" maxlength="32" value="${capital}"><button type="submit" class="action">Apply balance</button></div>
 <div id="capitalWarn" role="alert"></div></form>
 <p>Each strategy picks two stocks at ${amount(capital * 0.15)} each. Keep at least ${amount(capital * 0.10)} in cash when you rebalance.</p>
 ${budget(amount(capital * 0.30), amount(capital * 0.10))}</section></div>
 <section class="card">${heading("Starting holdings", tag(amount(row().start_cash) + " in cash before trades"))}
 ${fromCash
   ? `<p>You’ve deposited ${amount(capital)} and own no shares. Only purchases that fit the whole-share targets are made. Any money left after whole-share purchases and fees stays in cash.</p>`
   : `<div class="holdings">${inputs.map((s) => `<div class="security"><b>Stock ${s.symbol}</b><small>${s.held} shares × ${usd(s.close)}</small><strong>${usd(s.held * s.close)}</strong></div>`).join("")}</div>`}
 <p class="note">Your limit is ${pc(cap, 0)} per stock, or ${amount(capital * cap)} today. Each $1,000 bought or sold costs $1. No borrowing or short sales.</p></section>
 ${msg("Try both starting points.", "Compare the fees in Orders, then check the closing balance in Review. Switching between existing shares and all cash keeps your rankings and position limit.")}`
}
function demoTest() {
  const [a, b, c, e] = d().summary,
    D = list().find((v) => v.symbol === "D"),
    benchmarkD = d().benchmarkD
  const shock = (w) =>
    `<div class="stressbar"><div style="width:${pc(w / 0.45)}"></div></div><b class="bad">${amount(-capital * 0.20 * w + 0)}</b>`
  return `<div class="equal"><section class="card">${heading("What if D falls 20%?")}
 <p>Assume all other prices stay flat. This measures the effect of concentration at target weights before fees.</p>
 ${[
   ["Before limit", D.raw],
   ["After limit", D.weight],
 ]
   .map(([label, w]) => `<div class="stressrow"><span>${label} · ${pc(w, 0)}</span>${shock(w)}</div>`)
   .join("")}
 <div class="formula">${pc(D.weight, 0)} allocation × a 20% fall<strong>${pc(-0.2 * D.weight + 0, 1)} of the account</strong>${amount(capital * 0.20 * (D.raw - D.weight))} less downside after the cap</div></section>
 <section class="card">${heading("Compare like for like")}
 <p>The equal-weight benchmark targets 15% in each stock and 10% cash. Both start with the same account, pay the same fee and hold whole shares.</p>
 ${line("One-month fund return", pc(a.ret, 3))}${line("Equal-weight return", pc(b.ret, 3))}${line("Difference", pp(a.ret - b.ret))}
 <p class="note">The fund ends at ${money(a.equity)} versus ${money(b.equity)} for equal weight. ${a.equity === b.equity ? "Both finish level." : `That leaves you ${money(Math.abs(a.equity - b.equity))} ${a.equity > b.equity ? "ahead" : "behind"} after fees.`}</p></section></div>
 <section class="card">${heading("Double the trading cost", tag("One hypothetical month"))}
 ${table(
   ["Portfolio", "Fee rate", "Traded / NAV", "Trading costs", "Net return", "End value"],
   [a, b, c, e].map((x, i) => [
     i % 2 ? "Equal weight" : "Fund",
     i < 2 ? "0.10%" : "0.20%",
     pc(x.turnover),
     money(x.fees),
     pc(x.ret, 3),
     money(x.equity),
   ]),
   "",
   (j) => j === 0,
 )}
 <p class="note">Whole shares matter at ${amount(capital)}. The benchmark allocates ${amount(capital * 0.15)} to D, which buys ${benchmarkD} shares at $200 after cash checks. The remaining ${money(capital * 0.15 - 200 * benchmarkD)} stays in cash.</p></section>
 ${msg("One hypothetical month", "A, B, C and D move +4%, −2%, +1% and −8%. E and F stay flat. Cash earns no interest. One month cannot establish a track record.", "caution")}`
}
