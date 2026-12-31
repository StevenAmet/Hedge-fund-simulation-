// An editable, one-month portfolio. The only assumed returns are 0% on E and F.
const demo = () => basket === "demo"
const edits = () => source.lesson.map((x) => ({ ...x, gp: x.gp * 1e6, assets: x.assets * 1e6 }))
let inputs = edits()
inputs.forEach((v) => (names[v.symbol] = "Stock " + v.symbol))
const moneyCents = (x) => Math.round(x * 100)
const deltaName = (q) => (q === 0 ? "Hold" : (q > 0 ? "Buy " : "Sell ") + Math.abs(q))
function lessonSimulation() {
  const ranked = inputs.map((x) => ({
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
      const requested = Math.floor((100000 * weight) / s.close + 1e-8)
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
      cash = moneyCents(20000 - sum(rs, (x) => x.notional) - fee) / 100
      if (cash >= (100000 - fee) * 0.1) break
      const over = (x) => x.end_qty * x.open - x.weight * (100000 - fee)
      const cut = rs.filter((x) => x.end_qty > 0).sort((a, b) => over(b) - over(a))[0]
      cut.end_qty--
    }
    for (const v of rs) {
      v.shares = v.end_qty
      v.end_value = moneyCents(v.end_qty * v.end_close) / 100
      v.price_pnl = moneyCents(v.end_value - v.start_value - v.notional) / 100
      v.pnl = moneyCents(v.price_pnl - v.fee) / 100
      v.post_weight = (v.shares * v.open) / (100000 - fee)
    }
    const market = sum(rs, (v) => v.price_pnl),
      equity = moneyCents(100000 + market - fee) / 100
    const summary = {
      start: 100000,
      start_cash: 20000,
      cash,
      opening_cash: cash,
      post_cash: cash / (100000 - fee),
      fees: fee,
      market,
      dividends: 0,
      buys: sum(rs, (v) => Math.max(0, v.notional)),
      sales: sum(rs, (v) => Math.max(0, -v.notional)),
      equity,
      pnl: equity - 100000,
      ret: equity / 100000 - 1,
      turnover: sum(rs, (v) => Math.abs(v.notional)) / 100000,
    }
    return { rs, summary }
  }
  const a = run(cap, 10),
    b = run(0.3, 10, true)
  a.summary.equal_ret = b.summary.ret
  a.summary.equal_equity = b.summary.equity
  source.demo = {
    symbols: ranked.map((x) => x.symbol),
    months: [a.summary],
    stocks: a.rs,
    summary: [a.summary, b.summary, run(cap, 20).summary, run(0.3, 20, true).summary],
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
  if (!Number.isFinite(x) || value.trim() === "" || Math.abs(x) > 100000 || (field === "p1" && x <= 0)) {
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
 <label class="field">${title}<div class="inline"><input aria-label="${title}" type="number" step="any" id="newInput" value="${s[field] / (i === 2 ? 1e6 : 1)}"><button class="action">Apply</button></div></label>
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
 <p>Start with six hypothetical stocks. The goal is to beat an equal-weight portfolio after trading costs. Follow the steps or select a strategy to see how it picks two stocks.</p>
 ${rules.map((r, i) => `<button class="rulebtn" onclick="go(${i + 1})"><span class="icon"><svg width="26" height="26" viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${glyphs[i]}</svg></span><span><b>${steps[i + 1]}</b><small>${r}</small></span><span class="terr">→</span></button>`).join("")}</section>
 <section class="card dark"><div class="eyebrow">Starting paper account · USD</div>
 <div class="hero-value">$100,000</div><p>Each strategy has $30,000 to split between two picks. Keep at least $10,000 in reserve at the first rebalance.</p>
 <div class="budget"><span></span><span></span><span></span><span></span></div>
 ${["Momentum", "Value", "Quality", "Cash reserve"].map((s, i) => `<div class="row"><span><i class="swatch" style="background:${["#86d3b1", "#b3cae0", "#e2af7b", "#788f93"][i]}"></i>${s}</span><b>${i === 3 ? "$10,000" : "$30,000"}</b></div>`).join("")}</section></div>
 <section class="card">${heading("Starting holdings", tag("$20,000 in cash before trades"))}
 <div class="holdings">${inputs.map((s) => `<div class="security"><b>Stock ${s.symbol}</b><small>${s.held} shares × ${usd(s.close)}</small><strong>${usd(s.held * s.close)}</strong></div>`).join("")}</div>
 <p class="note">Each selection adds 15% of the account. The position limit is ${pc(cap, 0)}. Excess weight goes to cash. No borrowing or short sales. Each buy and sale costs 0.10% of its value.</p></section>
 ${msg("Try the original example first.", "Use Next to follow the eight steps. You can change the inputs and reset them at any time. Select Answer key to compare your result with the original figures.")}`
}
function demoTest() {
  const [a, b, c, e] = d().summary,
    D = list().find((v) => v.symbol === "D")
  const shock = (w) =>
    `<div class="stressbar"><div style="width:${pc(w / 0.45)}"></div></div><b class="bad">${usd(-20000 * w + 0)}</b>`
  return `<div class="equal"><section class="card">${heading("What if D falls 20%?")}
 <p>Assume all other prices stay flat. This measures the effect of concentration at target weights before fees.</p>
 ${[
   ["Before limit", D.raw],
   ["After limit", D.weight],
 ]
   .map(([label, w]) => `<div class="stressrow"><span>${label} · ${pc(w, 0)}</span>${shock(w)}</div>`)
   .join("")}
 <div class="formula">${pc(D.weight, 0)} allocation × a 20% fall<strong>${pc(-0.2 * D.weight + 0, 1)} of the account</strong>${usd(20000 * (D.raw - D.weight))} less downside after the cap</div></section>
 <section class="card">${heading("Compare like for like")}
 <p>The equal-weight benchmark targets 15% in each stock and 10% cash. Both start with the same account, pay the same fee and hold whole shares.</p>
 ${line("One-month fund return", pc(a.ret, 3))}${line("Equal-weight return", pc(b.ret, 3))}${line("Difference", pp(a.ret - b.ret))}
 <p class="note">The screenshot gives returns for A to D. This walkthrough assumes E and F are flat. There is no dividend or interest income.</p></section></div>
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
 <p class="note">The reserve is checked after fees. Whole shares can leave slightly more cash than the 10% minimum.</p></section>
 ${msg("How to test a longer history", "One month cannot establish a track record. For a ten-year study, use six years for development, two for validation and two for final evaluation. Track daily drawdowns.", "caution")}`
}
