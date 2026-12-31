function mandate() {
  if (demo()) return startExample()
  const k = basket === "smurfit"
  return `${stats()}<div class="cols">${chartCard()}<section class="card dark"><div class="eyebrow">Starting paper account · USD</div>
 <div class="hero-value">$100,000</div><p>Each strategy selects two stocks every month. Each selection is worth 15%.</p><div class="budget"><span></span><span></span><span></span><span></span></div>
 ${["Momentum", "Value", "Quality", "Cash reserve"].map((s, i) => `<div class="row"><span><i class="swatch" style="background:${["#86d3b1", "#b3cae0", "#e2af7b", "#788f93"][i]}"></i>${s}</span><b>${i === 3 ? "10%" : "30%"}</b></div>`).join("")}</section></div>
 <section class="card">${heading("The six-stock universe", tag("Long only · No leverage"))}
 <div class="holdings">${d()
   .symbols.map((s) => `<div class="security"><b>${s}</b><small>${names[s]}</small></div>`)
   .join("")}</div>
 <p class="note">The objective is to beat 15% in each stock plus 10% cash after costs. Cap any stock at 30%, leave the excess in cash and rebalance at the next opening price. Both books pay 0.10% on buys and sells.</p></section>
 ${k ? msg("Why start in December 2025?", "The first decision uses four complete post-merger quarters for Smurfit Westrock. The latest full month is November 2026. A separate December order preview is available in step 7.") : msg("Different stocks, different evidence.", "Packaging Corp. of America (PKG) replaces SW for this entire 2016–2025 experiment. The two histories are never joined.", "caution")}`
}
function factor(i) {
  const key = labels[i],
    rs = [...list()].sort((a, b) => a[key + "_rank"] - b[key + "_rank"]),
    r = row()
  const facts = [
    ["12 months ago", "1 month ago", "Momentum"],
    ["Trailing EPS", "Closing price", "Earnings yield"],
    ["Gross profit", "Total assets", "Profit / assets"],
  ]
  const values = (x) =>
    [
      [money(x.p12), money(x.p1)],
      [money(x.eps), money(x.close)],
      [compact(x.gp), compact(x.assets)],
    ][i]
  const explain = [
    "Divide the adjusted price one month ago by the price twelve months ago and subtract one. This skips the latest month.",
    "Divide earnings per share from the last four reported quarters by the month-end share price. A higher ratio can also reflect deteriorating expectations.",
    "Divide gross profit over four reported quarters by the latest reported assets. Asset-intensive businesses can rank lower even when their dollar profits are large.",
  ][i]
  const title = ["12–1 momentum", "Earnings yield", "Gross profitability"][i]
  const max = Math.max(0, ...rs.map((v) => v[key])),
    min = Math.min(0, ...rs.map((v) => v[key])),
    range = max - min || 1
  const topTwo = rs.slice(0, 2)
  const selected = rs.find((x) => x.symbol === sym),
    val = values(selected)
  const hint = demo()
    ? msg(
        ["Skip the latest month", "Check the earnings", "Compare profitability"][i],
        [
          "Use adjusted prices. Select a stock below and change its earlier price to see how the two winners change.",
          "Try changing B’s annual earnings per share from $5 to $2. Its price stays at $50. Watch its ranking change.",
          "Use four quarters of gross profit and the latest total assets. All the figures refer to the same currency.",
        ][i],
      )
    : msg(
        "Signal on " + dt(r.signal),
        [
          "Adjusted closes from " +
            dt(rs[0].date12) +
            " and " +
            dt(rs[0].date1) +
            ". The latest month is excluded.",
          "Four quarterly EPS figures filed before the signal date, divided by the unadjusted closing price.",
          "Both profit and assets are reported in USD. Only prior filings are eligible.",
        ][i],
      )
  return `${hint}
 <div class="cols"><section class="card">${heading(title, tag("Top two receive 15% each"))}
 <div style="margin-top:22px">${rs.map((v, j) => `<button class="barchart ${j < 2 ? "sel" : ""}" onclick="sym='${v.symbol}';render()" aria-label="Inspect ${v.symbol}"><span>${v.symbol}</span><div><i style="left:${pc((Math.min(v[key], 0) - min) / range)};width:${pc(Math.abs(v[key]) / range)};background:${j < 2 ? "#00705d" : v[key] < 0 ? "#c79367" : "#a7bbb6"}"></i><span style="position:absolute;left:${pc(-min / range)};height:100%;border-left:1px solid #627b7a"></span></div><b>${pc(v[key])}</b></button>`).join("")}</div>
 <div class="picks">${topTwo.map((v) => `<strong>${v.symbol} · 15%</strong>`).join("")}<small>${money(r.start * 0.15)} per pick</small></div><p class="note">Select a bar to check its calculation.</p></section>
 <section class="card">${heading(names[sym], tag("#" + selected[key + "_rank"] + " of 6"))}
 <div class="formula"><small>${val[i === 0 ? 1 : 0]} ÷ ${val[i === 0 ? 0 : 1]} ${i === 0 ? "− 1" : ""}</small><strong>${pc(selected[key])}</strong>${selected[key + "_rank"] <= 2 ? "Selected · 15% vote" : "Outside the top two"}</div>
 <p>${explain}</p>${demo() ? editCard(i, selected) : ""}<p class="note">${demo() ? "Input changes carry through the remaining steps." : i === 0 ? "Prices shown to cents. Rankings use the full adjusted values." : "Period ended " + dt(selected.period_end) + " · Filed " + dt(selected.filed) + ". Rounded display values may differ slightly."}</p></section></div>
 <section class="card">${heading("Ranking ledger", downloadBtn("saveMonth()"))}
 ${table(
   ["Stock", ...facts[i], ...(i && !demo() ? ["Filed"] : []), "Vote"],
   rs.map((v) => [
     "<b>" + v.symbol + "</b>",
     ...values(v),
     pc(v[key]),
     ...(i && !demo() ? [dt(v.filed)] : []),
     v[key + "_rank"] <= 2 ? '<span class="marker">15%</span>' : "—",
   ]),
   "",
   (j) => j < 2,
 )}</section>`
}
function combine() {
  return `<div class="equal"><section class="card">${heading("Set a position limit", '<b class="good" id="capVal"></b>')}
 <p>The six votes add up to 90%. Any weight over the limit stays in cash. Move the slider to test a lower cap.</p>
 <input aria-label="Position limit" type="range" min="15" max="30" step="5" value="${cap * 100}" oninput="cap=this.value/100;if(demo())lessonSimulation();paintCap()">
 <div class="row"><small>15%</small><small>30% mandate</small></div><div class="progress" id="allocation"></div><div id="weights"></div></section>
 <section class="card">${heading("Single-stock shock")}
 <div class="rule tools"><select aria-label="Stress name" id="shocked" onchange="paintCap()">${[...list()]
   .sort((a, b) => b.raw - a.raw)
   .map(
     (q) =>
       `<option value="${q.symbol}">${demo() ? names[q.symbol] : q.symbol + " · " + names[q.symbol]}</option>`,
   )
   .join("")}</select><b id="lossVal" class="bad"></b></div>
 <input type="range" aria-label="Price drop" min="5" max="50" step="5" value="${loss * 100}" oninput="loss=this.value/100;paintCap()">
 <div class="sideinfo" id="shock"></div><p class="note">All other prices stay flat. ${demo() ? "The position limit carries through steps 6–8. The shock only applies here." : "These adjustments only affect this page. The saved backtest stays unchanged."}</p></section></div>
 <section class="card">${heading("How the votes overlap", tag(period()))}<div id="combined"></div></section>`
}
function paintCap() {
  const rs = list(),
    w = (v) => Math.min(cap, v.raw),
    cash = 1 - sum(rs, w),
    a = rs.find((v) => v.symbol === $("shocked").value),
    v = row().start
  $("capVal").textContent = pc(cap, 0)
  $("lossVal").textContent = pc(-loss, 0)
  $("allocation").innerHTML =
    rs
      .map((s, i) =>
        w(s) ? `<div style="width:${pc(w(s))};background:${symbols[i]}">${s.symbol}</div>` : "",
      )
      .join("") + `<div style="width:${pc(cash)};background:#67747a">Cash</div>`
  $("weights").innerHTML =
    line("Stock exposure", pc(1 - cash, 0)) + line("Cash target", pc(cash, 0) + " · " + money(cash * v))
  $("shock").innerHTML =
    line("Before limit · " + pc(a.raw, 0), money(-a.raw * v * loss)) +
    line("After limit · " + pc(w(a), 0), money(-w(a) * v * loss)) +
    line("Impact on NAV", pc(-w(a) * loss))
  $("combined").innerHTML = table(
    ["Stock", "Momentum", "Value", "Quality", "Combined", "Target", "Target USD"],
    rs
      .map((v) => [
        v.symbol,
        ...labels.map((l) => (v[l + "_rank"] <= 2 ? '<span class="marker">15%</span>' : "—")),
        pc(v.raw, 0),
        "<b>" + pc(w(v), 0) + "</b>",
        money(w(v) * row().start),
      ])
      .concat([["Cash", "—", "—", "—", "10%", pc(cash, 0), money(cash * row().start)]]),
    "",
    (i) => rs[i]?.raw > cap + 1e-8,
  )
  markTables()
}
