"use strict"
const $ = (id) => document.getElementById(id)
const source = JSON.parse($("data").textContent)
// A fresh checkout contains the walkthrough. Historical data is built privately on demand.
if (!source.smurfit || !source.decade) {
  const selector = $("basket")
  selector.querySelectorAll('option:not([value="demo"])').forEach((choice) => choice.remove())
  $("basketwrap").style.display = "none"
}

const steps = ["Mandate", "Momentum", "Value", "Quality", "Combine", "Backtest", "Orders", "Review"]
const titles = [
  "Your portfolio",
  "Rank price momentum",
  "Find value in earnings",
  "Measure business quality",
  "Combine the strategies",
  "Test the portfolio",
  "Calculate the orders",
  "Review the results",
]
const labels = ["momentum", "value", "quality"]
const names = source.names
let basket = source.initialStudy || "demo",
  step = 0,
  ix = basket === "demo" ? 0 : source[basket].months.length - 1,
  view = 0,
  cap = 0.3,
  loss = 0.2,
  sym = basket === "demo" ? "A" : source[basket].symbols[0],
  showPreview = false
const d = () => source[basket],
  row = () => d().months[ix],
  list = () => d().stocks.slice(ix * 6, ix * 6 + 6)
const usd = (x, n = 0) =>
  x.toLocaleString("en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: n,
    maximumFractionDigits: n,
  })
const pc = (x, n = 2) => (100 * x).toFixed(n) + "%"
const sign = (x) => (x > 0 ? "+" : "")
const pp = (x) => sign(x) + (100 * x).toFixed(2) + " pp"
const tone = (x) => (x > 0 ? "good" : x < 0 ? "bad" : "")
const month = (x) =>
  new Date(x + "-01T12:00Z").toLocaleDateString("en-GB", { month: "short", year: "numeric", timeZone: "UTC" })
const dt = (x) =>
  new Date(x + "T12:00Z").toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  })
const period = () => (demo() ? "Example month" : month(row().month))
const pad = (i) => String(i).padStart(2, "0")
const money = (x) => usd(x + 0, 2),
  change = (x) => `<span class="${tone(x)}">${sign(x) + money(x)}</span>`
const amount = (x) => money(x).replace(/\.00$/, "")
const tag = (x) => `<span class="tag">${x}</span>`
const compact = (x) => (Math.abs(x) >= 1e9 ? usd(x / 1e9, 2) + "bn" : usd(x / 1e6, 1) + "m")
const sum = (a, f) => a.reduce((z, x) => z + f(x), 0)
const stat = (key, v, n, t = "", topic = key) =>
  `<div class="stat"><div class="eyebrow">${labelled(key, topic)}</div><span class="big ${t}">${v}</span><small>${n}</small></div>`
const msg = (head, body, c = "") => `<div class="ribbon ${c}"><b>${head}</b><span>${body}</span></div>`
const heading = (title, extra = "", topic = title) =>
  `<div class="top"><h2>${labelled(title, topic)}</h2>${extra}</div>`
const line = (label, v, topic = label) =>
  `<div class="row lineitem"><span>${labelled(label, topic)}</span><b>${v}</b></div>`
function budget(strategyAmount, cashAmount) {
  const parts = [...labels, "reserve"]
  const bar = parts.map((part) => `<span style="background:var(--${part})"></span>`).join("")
  const rows = parts.map((part, i) => {
    const cash = part === "reserve"
    const name = cash ? "Cash reserve" : steps[i + 1]
    return `<div class="row"><span><i class="swatch" style="background:var(--${part})"></i>${cash || !demo() ? labelled(name) : name}</span><b>${cash ? cashAmount : strategyAmount}</b></div>`
  })
  return `<div class="budget" aria-hidden="true">${bar}</div>${rows.join("")}`
}
function table(cols, rs, klass = "", sel = () => false) {
  const headers = cols.map((col) => {
    const [label, topic] = Array.isArray(col) ? col : [col, col]
    return `<th scope="col">${labelled(label, topic)}</th>`
  })
  return `<div class="scroll"><table class="${klass}"><thead><tr>${headers.join("")}</tr></thead><tbody>${rs.map((r, i) => `<tr class="${sel(i) ? "selected" : ""}">${r.map((x) => `<td>${x}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`
}
function download(file, rows) {
  const fields = Object.keys(rows[0])
  const quote = (x) => '"' + String(x ?? "").replaceAll('"', '""') + '"'
  const content = [fields.join(","), ...rows.map((r) => fields.map((k) => quote(r[k])).join(","))].join(
    "\r\n",
  )
  const a = document.createElement("a")
  a.href = URL.createObjectURL(new Blob([content], { type: "text/csv;charset=utf-8" }))
  a.download = file + ".csv"
  a.click()
  setTimeout(() => URL.revokeObjectURL(a.href), 1000)
}
function downloadBtn(action, label = "Export CSV ↓") {
  return `<button class="plain" onclick="${action}">${label}</button>`
}
function saveMonth() {
  download("ledger-" + basket + "-" + (row().month || startingName()), list())
}
function go(i) {
  step = i
  showPreview = false
  view = 0
  if (!demo()) cap = 0.3
  loss = 0.2
  sym = demo() && step > 0 && step < 4 ? ["A", "B", "C"][step - 1] : d().symbols[0]
  render()
  window.scrollTo(0, 0)
}
$("steps").innerHTML = steps.map((s, i) => `<option value="${i}">${pad(i + 1)} &nbsp; ${s}</option>`).join("")
$("steps").onchange = (e) => go(+e.target.value)
$("basket").value = basket
$("basket").onchange = (e) => {
  basket = e.target.value
  cap = 0.3
  fromCash = false
  inputs = edits()
  if (demo()) lessonSimulation()
  ix = d().months.length - 1
  go(step)
}
$("month").onchange = (e) => {
  showPreview = +e.target.value === -1
  ix = showPreview ? d().months.length - 1 : +e.target.value
  sym = d().symbols[0]
  cap = 0.3
  loss = 0.2
  render()
}
$("next").onclick = () => go((step + 1) % 8)
$("prev").onclick = () => go(step - 1)
function render() {
  closeHelp()
  if (demo()) lessonSimulation()
  $("reset").hidden = !demo() || step === 0
  $("lesson").textContent = demo() ? "Answer key" : "Retail example"
  $("startwrap").hidden = !demo() || step !== 0
  for (const [id, on] of [["existing", !fromCash], ["deposit", fromCash]]) {
    $(id).setAttribute("aria-pressed", String(on))
    $(id).classList.toggle("on", on)
  }
  $("nav").innerHTML = steps
    .map(
      (s, i) =>
        `<button onclick="go(${i})" ${step === i ? 'aria-current="step"' : ""}><b>${pad(i + 1)}</b>${s}</button>`,
    )
    .join("")
  $("steps").value = step
  $("counter").textContent = "Step " + (step + 1) + " of 8"
  $("kicker").textContent =
    "Step " +
    pad(step + 1) +
    " / 08     ·     " +
    (demo() ? (step === 0 ? "Retail investor" : fromCash ? "All cash start" : "Existing shares")
      : basket === "smurfit" ? "Smurfit basket" : "Separate 10-year study")
  $("kicker").insertAdjacentHTML("beforeend", help(step === 0 ? "Investment mandate" : titles[step]))
  $("title").textContent = demo() && step === 0 ? `Your ${amount(capital)} portfolio` : titles[step]
  const showMonths = !demo() && step !== 0 && step !== 5 && d().months.length > 0
  $("month").innerHTML = !showMonths
    ? ""
    : d()
        .months.map((r, i) => `<option value="${i}">${month(r.month)}</option>`)
        .join("") + (step === 6 && d().preview ? '<option value="-1">Dec 2026 · preview</option>' : "")
  $("month").disabled = !showMonths
  $("monthwrap").hidden = !showMonths
  if (showMonths) $("month").value = showPreview ? -1 : ix
  $("prev").style.visibility = step ? "visible" : "hidden"
  $("next").textContent = step === 7 ? "Return to mandate ↑" : "Next · " + steps[step + 1] + "  →"
  $("screen").innerHTML = [
    mandate,
    () => factor(0),
    () => factor(1),
    () => factor(2),
    combine,
    backtest,
    orders,
    review,
  ][step]()
  if ($("chart")) draw()
  if (step === 4) paintCap()
  if (step === 6) netChecks()
  if (step === 7) reconcile()
  markTables()
}
function chartCard() {
  return `<section class="card chartcard">${heading("Portfolio path", '<div class="toggle"><button id="navBtn" onclick="view=0;draw()">Equity</button><button id="ddBtn" onclick="view=1;draw()">Drawdown</button></div>')}
 <div class="legend"><span><i></i>Fund</span><span><i class="bench"></i>Equal weight</span><span>${month(d().summary[0].start)} – ${month(d().summary[0].end)}</span></div>
 <div id="chart" class="chart" role="img" aria-label="Daily fund and benchmark path. Point to see values."></div></section>`
}
function draw() {
  const elem = $("chart")
  if (!elem) return
  $("navBtn").className = view ? "" : "on"
  $("ddBtn").className = view ? "on" : ""
  const series = [
    { date: d().months[0].signal, equity: d().summary[0].begin, equal: d().summary[1].begin, equity_dd: 0, equal_dd: 0 },
    ...d().daily,
  ]
  const width = elem.clientWidth,
    h = elem.clientHeight,
    low = width < 460
  const a = series.map((x) => (view ? x.equity_dd : x.equity)),
    b = series.map((x) => (view ? x.equal_dd : x.equal))
  const l = low ? 52 : 60,
    r = width - 13,
    t = 12,
    bt = h - 28
  const bottom = Math.min(...a, ...b),
    ceiling = Math.max(...a, ...b)
  const base = Math.pow(10, Math.floor(Math.log10((ceiling - bottom) / 4)))
  const unit = [1, 1.5, 2, 2.5, 3, 4, 5, 7.5, 10].find((v) => v * base >= (ceiling - bottom) / 5) * base
  const min = Math.floor(bottom / unit) * unit,
    max = Math.ceil(ceiling / unit) * unit
  const x = (i) => l + ((r - l) * i) / (a.length - 1),
    y = (v) => t + ((bt - t) * (max - v)) / (max - min),
    xy = (arr) => arr.map((v, i) => x(i).toFixed(2) + "," + y(v).toFixed(2)).join(" ")
  let content = ""
  for (let v = min; v <= max + unit * 0.001; v += unit)
    content += `<path d="M${l} ${y(v)} H${r}" stroke="var(--line)" stroke-dasharray="3 4"/><text x="${l - 7}" y="${y(v) + 4}" text-anchor="end">${view ? pc(Math.abs(v) < 0.00001 ? 0 : v, unit === 0.025 ? 1 : 0) : "$" + Number((v / 1000).toFixed(1)) + "k"}</text>`
  const count = low ? 3 : 6
  for (let j = 0; j < count; j++) {
    const i = Math.round(1 + ((a.length - 2) * j) / (count - 1)),
      s = series[i].date
    content += `<text x="${x(i)}" y="${h - 5}" text-anchor="${j === 0 ? "start" : j === count - 1 ? "end" : "middle"}">${basket === "smurfit" ? month(s.slice(0, 7)).replace(" 20", " ’") : s.slice(0, 4)}</text>`
  }
  elem.innerHTML = `<svg width="100%" height="100%" viewBox="0 0 ${width} ${h}" fill="var(--muted)" font-size="10.5"><defs><linearGradient id="wash" x1="0" x2="0" y1="0" y2="1"><stop offset="0%" stop-color="var(--primary)" stop-opacity=".16"/><stop offset="100%" stop-color="var(--primary)" stop-opacity=".01"/></linearGradient></defs>
 ${content}<polygon fill="url(#wash)" points="${l},${bt} ${xy(a)} ${r},${bt}"/>
 <polyline stroke="var(--benchmark)" stroke-width="1.7" stroke-dasharray="6 3" points="${xy(b)}" fill="none" stroke-linejoin="round"/><polyline stroke="var(--primary)" stroke-width="2.2" fill="none" stroke-linejoin="round" points="${xy(a)}"/>
 <circle r="3.5" cx="${r}" cy="${y(a.at(-1))}" fill="var(--primary)"/><circle r="3" cx="${r}" cy="${y(b.at(-1))}" fill="var(--benchmark)"/><line id="guide" stroke="var(--muted)" y1="${t}" y2="${bt}" visibility="hidden"/></svg><div class="tip" id="tip" hidden></div>`
  elem.onpointermove = elem.onpointerdown = (e) => {
    const display = (v) => (view ? pc(v) : money(v)),
      i = Math.min(
        a.length - 1,
        Math.max(
          0,
          Math.round(((e.clientX - elem.getBoundingClientRect().left - l) / (r - l)) * (a.length - 1)),
        ),
      )
    const pop = $("tip")
    pop.hidden = false
    pop.textContent = dt(series[i].date) + "\nFund   " + display(a[i]) + "\nEqual   " + display(b[i])
    pop.style.top = "12px"
    pop.style.left =
      Math.max(0, Math.min(width - pop.offsetWidth, x(i) + (x(i) > width * 0.5 ? -pop.offsetWidth - 7 : 8))) +
      "px"
    $("guide").setAttribute("x1", x(i))
    $("guide").setAttribute("x2", x(i))
    $("guide").setAttribute("visibility", "visible")
  }
  elem.onpointerleave = () => {
    $("tip").hidden = true
    $("guide").setAttribute("visibility", "hidden")
  }
}
function markTables() {
  document.querySelectorAll(".scroll").forEach((t) => {
    const wide = t.scrollWidth > t.clientWidth + 6
    t.classList.toggle("isWide", wide)
    if (wide) {
      t.tabIndex = 0
      t.setAttribute("aria-label", "Scroll horizontally to see all columns")
    }
  })
}
window.addEventListener("resize", () => {
  if ($("chart")) draw()
  markTables()
})
document.fonts.ready.then(markTables)
function stats() {
  const [a, b] = d().summary
  return `<div class="stats">${stat("Ending value", money(a.equity), "From " + usd(a.begin))}${stat("Net return", sign(a.total) + pc(a.total), "Benchmark " + pc(b.total), tone(a.total))}${stat("Return gap", pp(a.total - b.total), "After trading costs", tone(a.total - b.total))}${stat("Max drawdown", pc(a.dd), "Daily peak to trough", "bad")}</div>`
}
