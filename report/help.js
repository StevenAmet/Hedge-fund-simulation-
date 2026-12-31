// Explanations use the displayed simulation. Read changing amounts when help opens,
// including after a price edit, a different month or a move of the risk sliders.
const gapExample = () => {
  const [fund, equal] = d().summary
  const fundReturn = demo() ? fund.ret : fund.total
  const benchmark = demo() ? equal.ret : equal.total
  return `Fund ${pc(fundReturn, 3)} vs benchmark ${pc(benchmark, 3)}. The gap is ${pp(fundReturn - benchmark)}.`
}
const selectedFactor = () => {
  const stock = list().find((s) => s.symbol === sym)
  const key = labels[step - 1]
  const rank = stock[key + "_rank"]
  const score = pc(stock[key])
  const reading = [
    `The adjusted price moved from ${money(stock.p12)} to ${money(stock.p1)}. That gives ${score} momentum.`,
    `${money(stock.eps)} in earnings per share divided by ${money(stock.close)} gives a yield of ${score}.`,
    `${compact(stock.gp)} of gross profit divided by ${compact(stock.assets)} of assets gives ${score}.`,
  ][step - 1]
  return `${sym} ranks ${rank} of 6. ${reading} ${rank <= 2 ? "It earns a 15% vote." : "Only the top two earn a vote."}`
}
const shockExample = () => {
  const stock = list().find((s) => s.symbol === $("shocked").value)
  const weight = Math.min(stock.raw, cap)
  return `${stock.symbol} at ${pc(weight, 0)} of the fund × a ${pc(loss, 0)} fall = ${pc(-weight * loss + 0)} of the account, or ${money(-row().start * weight * loss + 0)}.`
}
const costExample = () => {
  const { sales, buys, fees } = orderTotals()
  return `${money(sales + buys)} traded at 0.10% costs ${money(fees)} after rounding each order to cents.`
}
const equityExample = () => {
  const r = row()
  return `${money(r.equity - r.cash)} in shares + ${money(r.cash)} in cash = ${money(r.equity)}.`
}
const gapMeaning =
  "Subtract the equal-weight return from the fund return. A positive gap means the fund finished ahead. “pp” means percentage points."
const turnover =
  "Add purchases and sales, then divide by the account value at the start of the month. Both sides count, even if they cancel out in cash."
const priceEffect =
  "The gain or loss from changing prices. Take the ending value of the shares, subtract the starting value and purchases, then add sales."
const feeMeaning =
  "The simulation charges a percentage of every purchase and sale. Each order’s cost is rounded to cents. Holding a stock costs nothing here."
const voteMeaning =
  "Each strategy gives its two highest-ranked stocks 15% of the account each. A dash means no vote from that strategy."
const dividends =
  "Cash distributions credited to the shares held before the ex-dividend date. The A–F example assumes no dividends."
const compared =
  "The comparison account targets 15% in each of the six stocks and 10% in cash. It uses the same trading costs and whole-share rules."
const accountStart = () => demo() ? capital : d().summary[0].begin
const topics = {
  // Navigation and mandate
  "Investment mandate": [
    "Your mandate is the set of rules for this personal account. Compare the three strategies with an equal-weight portfolio after fees.",
    "Use the numbered steps to follow one decision from ranking to the closing balance. No real trades are sent.",
  ],
  "Rank price momentum": [
    "Which stocks gained the most before the latest month? Rank the six price changes from highest to lowest.",
    "Select a bar to see the calculation for that stock.",
  ],
  "Find value in earnings": [
    "Compare each company’s recent earnings with its share price. The two highest ratios each earn a vote.",
    "A high yield can also reflect a falling share price. The score uses past earnings.",
  ],
  "Measure business quality": [
    "This rule measures how much gross profit a business generates per dollar of assets. The two highest ratios each earn a vote.",
    "A smaller company can earn less in total and still rank higher.",
  ],
  "Combine the strategies": [
    "Add each stock’s votes, then apply the position limit. Overlapping picks can concentrate the account in a single company.",
    "Move the limit to see what goes into cash. The shock slider tests one price fall separately.",
  ],
  "Test the portfolio": [
    "Compare the fund with the same six stocks held at equal weights. Then check whether higher fees change the result.",
    () =>
      demo()
        ? "This is one hypothetical month. The 20% shock is a separate scenario."
        : "The chart and results cover the full study. These are retrospective simulations.",
  ],
  "Calculate the orders": [
    "Compare the desired shares with the shares already held. Only the difference needs to trade.",
    "Check pending orders before counting a new trade. This worksheet never submits orders.",
  ],
  "Review the results": [
    "Trace the change in account value back to prices, dividends and fees. Then compare cash and shares with the simulated statement.",
    equityExample,
  ],
  Example: [
    "A–F is an editable exercise. The historical examples use saved data for separate baskets and periods.",
    "Switching examples resets worksheet edits. The histories are never joined together.",
  ],
  "Holding month": [
    "The month in which the portfolio is held. The signal comes from the previous month’s close and the trade is simulated at the next open.",
    "A preview shows planned trades only. It adds no returns to the history.",
  ],
  "One account, three strategies": [
    "Every month, three rules rank the same six stocks. Each rule splits 30% of the account between two winners.",
    "If a stock wins twice, it gets two votes worth 30% before the position limit.",
  ],
  "Starting balance": [
    "Enter the account’s total value, including any shares. Changing the amount resizes the sample holdings but keeps your score and position limit edits.",
    "Try 5000, $5,000.50 or 5k. Only whole shares are used and any unspent money stays in cash.",
  ],
  "Starting point": [
    () => `Existing shares scales the sample positions to your ${amount(capital)} account. All cash starts with no shares. The benchmark starts the same way.`,
    "Switching changes the shares you need to trade and the fees. Your scoring inputs and position limit stay the same.",
  ],
  "Starting paper account": [
    () => `You start with ${amount(accountStart())} in this paper portfolio. You can only invest available money. The account never borrows or sells short.`,
    () => `Each strategy gets ${amount(accountStart() * 0.3)} at the start. Two selections per strategy means ${amount(accountStart() * 0.15)} per pick before limits.`,
  ],
  "Cash reserve": [
    "The model keeps at least 10% of account value in cash after fees at each rebalance. Unused allocations also stay in cash.",
    "This is a minimum. The actual cash percentage can move as share prices change.",
  ],
  "Starting holdings": [
    "These are the shares owned before rebalancing. Multiply shares by the last closing price to value each position.",
    () => `You hold ${money(capital - row().start_cash)} in shares and ${money(row().start_cash)} in cash, for a total of ${money(capital)}.`,
  ],
  "The six-stock universe": [
    "The universe is the list of eligible stocks. A stock can be eligible without winning a place in the portfolio.",
    "Both studies use companies selected in hindsight. Results can look different if failed or delisted companies are included.",
  ],

  // Factor definitions and input units
  Momentum: [
    "Measures the price change from twelve months ago to one month ago, skipping the most recent month. Higher changes rank first.",
    "For example, $80 rising to $100 gives $100 ÷ $80 − 1 = 25%.",
  ],
  Value: [
    "Ranks earnings per share divided by the closing share price. A higher ratio means more past earnings per dollar of share price.",
    "For example, $5 of earnings at $50 gives a 10% earnings yield.",
  ],
  Quality: [
    "Ranks the last four quarters of gross profit relative to the latest reported assets. A larger ratio ranks higher.",
    "For example, $120 million in gross profit on $200 million of assets gives 60%.",
  ],
  "12–1 momentum": [
    "Divide the adjusted price one month ago by the price twelve months ago, then subtract 1. The latest month has no effect.",
    selectedFactor,
  ],
  "Earnings yield": [
    "Trailing earnings per share divided by the share price. A 10% yield means $10 of past earnings per $100 of share price. Future returns can differ.",
    selectedFactor,
  ],
  "Gross profitability": [
    "Four quarters of gross profit divided by the latest total assets. A 60% score means $0.60 of gross profit per dollar of assets.",
    selectedFactor,
  ],
  "Selected stock": [
    "The score determines the rank within this group. Rank 1 is highest. The highlighted rows show the two winners.",
    selectedFactor,
  ],
  "Adjusted price one month ago": [
    "Edit the later of the two historical prices in dollars. Adjusted prices account for splits and dividends.",
    "Apply recalculates the rankings and later steps. Reset inputs restores the original exercise.",
  ],
  "Trailing EPS in USD": [
    "Enter four quarters of earnings per share in dollars. A negative amount represents a loss.",
    "Try $2 for B and select Apply. At a $50 price its yield becomes 4%. Reset inputs restores all edits.",
  ],
  "Gross profit in USD millions": [
    "Enter gross profit for the last four quarters in millions of dollars. Enter 120 for $120 million.",
    "Apply updates this stock’s score using the same assets. Reset inputs restores all edits.",
  ],
  "Ranking ledger": [
    "The table lists the inputs behind each score. The top two get a vote even if all scores are negative. Ties are settled alphabetically by ticker.",
    "The CSV includes all six stocks. The model ranks the underlying numbers before rounding for display.",
  ],
  Stock: [
    "The letter or ticker identifies one stock. A–F stand for hypothetical companies. Cash and total rows are shown separately when relevant.",
  ],
  "12 months ago": [
    "Adjusted closing price at the end of the month one year before ranking. This is the starting price for momentum.",
  ],
  "1 month ago": [
    "Adjusted closing price one month before ranking. Stopping here leaves the most recent month out of the comparison.",
  ],
  "Trailing EPS": [
    "EPS means earnings per share. Add the latest four reported quarters to estimate one year of earnings for one share.",
    "Negative EPS means the business reported a loss over those quarters.",
  ],
  "Closing price": [
    "The closing price of one share on the ranking date. The value rule uses this price for the earnings yield.",
  ],
  "Gross profit": [
    "Revenue less the direct cost of goods sold, added over four reported quarters. Operating expenses, interest and taxes are not deducted here.",
    "The table uses m for millions and bn for billions of US dollars.",
  ],
  "Total assets": [
    "The resources reported on the latest balance sheet, such as cash, inventory and equipment. Use one balance sheet for this figure.",
  ],
  "Profit / assets": [
    "Divide four quarters of gross profit by the latest total assets. This compares how much gross profit each dollar of assets generated.",
  ],
  Filed: [
    "When the latest required filing was submitted. The simulation uses reports filed before the ranking date. It waits until the next month to use same-day filings.",
  ],
  Vote: [voteMeaning, () => `One vote this month represents ${money(row().start * 0.15)} before limits.`],
  Votes: [
    "The number of strategies that picked this stock, from zero to three. Every vote adds 15 percentage points before the cap.",
  ],
  Yield: [
    "The last four quarters of earnings per share divided by the share price. The two highest earnings yields win a value vote.",
  ],

  // Portfolio construction
  "Set a position limit": [
    "This caps the target share of the account in any one company. Unused weight stays in cash.",
    () =>
      demo()
        ? `The current ${pc(cap, 0)} limit also applies to the remaining steps. Reset inputs restores 30%.`
        : "The slider affects this page only. The saved study uses a 30% limit.",
  ],
  "Stock exposure": [
    "The sum of all target stock weights after applying the limit. The balance stays in cash.",
    "For example, 75% exposure means $75 in stocks for every $100 in the account.",
  ],
  "Cash target": [
    "Subtract all capped stock weights from 100%. This gives planned cash before fees and whole-share rounding.",
    () => {
      const cash = 1 - sum(list(), (s) => Math.min(s.raw, cap))
      return `${pc(cash, 0)} of ${money(row().start)} = ${money(cash * row().start)} in planned cash.`
    },
  ],
  "Single-stock shock": [
    "Choose a stock and move the slider to test a price drop. All other prices stay flat. This scenario leaves the simulated trades unchanged.",
    shockExample,
  ],
  "Before limit": [
    "The dollar loss if the chosen stock falls and receives the full weight of all its votes. The percentage beside the label is its uncapped weight.",
  ],
  "After limit": [
    "The dollar loss on the same price drop using the capped weight. The difference shows how much the limit reduced this particular loss.",
    shockExample,
  ],
  "Impact on NAV": [
    "NAV means net asset value. In this account that is the value of all shares plus cash. This figure shows the loss as a percentage of the entire account.",
    shockExample,
  ],
  "How the votes overlap": [
    "A 15% mark means the strategy picked that stock. Add each row, cap the total and move the excess to cash. Highlighted rows went over the limit.",
    "A stock can receive up to three votes. Several strategies can therefore share the same risk.",
  ],
  Combined: [
    "The sum of all three votes before the position limit. Three selections give one stock 45%. Cash starts with a 10% reserve.",
  ],
  Target: [
    "The desired percentage of the account after applying the stock limit. Cash includes any weight removed by the limit.",
  ],
  "Target USD": [
    "Multiply the target percentage by the starting account value to get the intended dollar position. The final amount depends on prices and whole shares.",
  ],

  // Comparisons, costs and the optional historical studies
  "What if D falls 20%?": [
    "Multiply D’s weight by 20% and by the starting account. The two bars compare the same hypothetical loss before and after the position limit.",
    "This test is separate from the worked month, in which D falls 8%.",
  ],
  "Compare like for like": [compared, gapExample],
  "One-month fund return": [
    "The gain or loss after fees divided by starting equity. A negative return means the simulated account lost money.",
    () => `${money(row().pnl)} ÷ ${money(row().start)} = ${pc(row().ret, 3)}.`,
  ],
  "Equal-weight return": [
    compared,
    () =>
      `The comparison account ends at ${money(row().equal_equity)}, a return of ${pc(row().equal_ret, 3)}.`,
  ],
  Difference: [
    gapMeaning,
    () =>
      demo() ? gapExample() : "For example, a 3% fund return and a 1% benchmark return give a gap of +2 pp.",
  ],
  "Double the trading cost": [
    "The same portfolios are simulated with a fee of 0.10% and again at 0.20%. Compare the net returns to see how much the result depends on fees.",
    "The cash check runs again at each rate, so the number of shares can also change.",
  ],
  Portfolio: [
    "Each row is a separate run. Fund uses the three rankings. Equal weight spreads its stock allocation across all six names.",
  ],
  "Fee rate": [
    "The percentage charged on the value of each buy and sale. At 0.10% a $1,000 trade costs $1. At 0.20% it costs $2.",
  ],
  "Traded / NAV": [
    turnover,
    () =>
      `Fund turnover is ${money(row().buys + row().sales)} ÷ ${money(row().start)} = ${pc(row().turnover)}.`,
  ],
  "Trading costs": [feeMeaning],
  "Net return": [
    "Ending account value divided by starting value, minus one. The result includes any dividends and deducts simulated trading costs.",
    "For example, $100 growing to $105 after fees gives a net return of 5%.",
  ],
  "End value": [
    "The account value at the end of the period in that row. This includes both shares at closing prices and remaining cash.",
  ],
  "Ending value": [
    "The value of the whole fund after the last close in the study, including uninvested cash, dividends and trading costs.",
    () =>
      `The study began with ${money(d().summary[0].begin)} and ended with ${money(d().summary[0].equity)}.`,
  ],
  "Return gap": [
    gapMeaning,
    "For example, −2% versus −5% is a positive gap of 3 pp. Both portfolios still lost money.",
  ],
  "Max drawdown": [
    "The largest percentage fall from a previous daily high over this period. A fall from $100 to $80 is a 20% drawdown.",
    "The account can recover later and still show a large maximum drawdown.",
  ],
  "Portfolio path": [
    "The solid blue line tracks the fund. The dashed violet line tracks the equal-weight portfolio. Tap or point at a date to compare them.",
    () =>
      view
        ? "Drawdown shows each account’s percentage fall from its own prior high. Zero means it is at a high."
        : "Equity is the total daily value of shares and cash. A higher line means a larger account on that date.",
  ],
  "After costs": [
    "Compare the fund’s advantage or shortfall at two fee rates. The dividend and order totals refer to the original fund run.",
    gapExample,
  ],
  "At 0.10% per trade": [gapMeaning, gapExample],
  "At 0.20% per trade": [
    "The fund’s return minus the benchmark return when both pay double the usual fee. A smaller gap indicates that the extra costs hurt the fund more.",
  ],
  "Total dividends": [dividends],
  "Filled orders": [
    "The number of simulated buy and sell orders that changed a holding. One order can cover many shares. A hold adds nothing to the count.",
  ],
  "Trading cost and position limit tests": [
    "Each row changes the allocation rule or trading cost across the same dates. Compare net return and drawdown together.",
    "Removing the 30% cap allows one stock to take all three votes, or 45% of the account.",
  ],
  Annualised: [
    "The constant yearly growth rate that would turn the starting account into the ending account. It includes compounding.",
    "Divide ending value by starting value, raise the ratio to 12 divided by the number of months, then subtract 1.",
  ],
  "Monthly turnover": [
    "The average of monthly purchases plus sales divided by each month’s starting account value. It includes the first investment.",
    "A 40% average means the portfolio traded about $40 per $100 of equity each month.",
  ],
  Costs: [feeMeaning],
  "Six years, two years, two years": [
    "The ten-year study is split into development, validation and final test periods. The same rules and holdings carry through the boundaries.",
    "These are retrospective checks on a fixed group of surviving companies. The final period is not a live forecast.",
  ],
  Period: [
    "Development is the first six years. Validation and the final test are two years each. Each row reports the cumulative result for its own period.",
  ],
  Dates: ["The first and last calendar years included in the period. Returns cover the whole interval."],
  Fund: [
    "The return earned by the three-strategy portfolio over the time shown in this row, including dividends and trading costs.",
  ],
  "Equal weight": [compared],
  "Fund drawdown": [
    "The worst fall from a daily high within this period. The running high starts again at the opening balance of each period.",
  ],
  "Monthly returns": [
    "Read across a row to compare both accounts for one month. The latest month is first. Turnover and costs refer to the fund.",
    "Returns compound. Multiply one plus each monthly return and subtract 1 to get the full result.",
  ],
  Month: [
    "The holding month. Orders are based on the previous month’s close, and holdings are valued at the end of this month.",
  ],
  Turnover: [turnover],

  // Orders and cash checks
  "Rebalance worksheet": [
    "Compare shares already owned with the desired holding. The difference becomes a simulated buy or sale at the next open.",
    "The highlighted row is worked through below the table. The CSV contains the underlying order records.",
  ],
  Held: [
    "The number of shares owned before this rebalance. Subtract this number from the desired opening holding to calculate the order.",
  ],
  "At open": [
    "Total shares held just after the simulated opening trades. An opening price gap or the minimum cash rule can reduce the planned holding.",
  ],
  Order: [
    "The change in shares. Buy adds to the position, sell reduces it and hold means no trade.",
    "For example, moving from 20 to 15 shares requires selling 5.",
  ],
  "Trade size": [
    "The absolute number of shares bought or sold multiplied by the opening price. Both buys and sales are shown as positive dollar amounts here.",
  ],
  Fee: [feeMeaning, "For example, selling 5 shares at $200 trades $1,000. At 0.10% that costs $1."],
  "Last close": [
    "The last available closing price used to size the planned position. The following opening price can differ.",
  ],
  "Target %": [
    "The percentage of account value assigned to this stock after votes and the position limit. A zero target means any existing shares are sold.",
  ],
  Planned: [
    "Target dollars divided by the previous closing price, rounded down to whole shares. This is the intended total holding before the opening checks.",
  ],
  "Open price": [
    "The price used to simulate the order at the start of the next session. In A–F it matches the last close. Historical prices can move overnight.",
  ],
  "Cash after orders": [
    "Start with available cash, add sales and any opening dividends, then subtract purchases and fees. A sale releases cash without creating an automatic profit.",
    costExample,
  ],
  "Starting cash": [
    "Money available before the simulated opening trades. This excludes the value of shares already held.",
  ],
  "Opening dividends": [
    "Cash credited at the opening session on shares owned before the ex-dividend date. Later dividends appear in the monthly review.",
  ],
  Sales: [
    "Cash received from selling shares at the simulated open, before fees. The proceeds increase available cash.",
  ],
  Purchases: [
    "Cash spent on shares bought at the simulated open, before fees. The minus sign means cash left the account to buy shares.",
  ],
  "Order costs": [feeMeaning, costExample],
  "Cash after fees": [
    "Actual cash left after the simulated orders. The account must retain at least 10% of opening equity after fees.",
    () => {
      const { start, credits, sales, buys, fees, cash } = orderTotals()
      return `${money(start + credits)} available + ${money(sales)} sales − ${money(buys)} purchases − ${money(fees)} fees = ${money(cash)}.`
    },
  ],
  "Check open orders": [
    "This check subtracts compatible pending orders from the required trade to avoid counting the same shares twice. It leaves the simulated results unchanged.",
    "If a sale of 5 is needed and 2 are already pending, enter −2. Only 3 remain to sell.",
  ],
  Needed: [
    "The full change required before checking pending orders. Positive numbers mean buy, negative numbers mean sell, and zero means hold.",
  ],
  Pending: [
    "Enter whole shares already waiting to trade. Use a plus sign or a positive number for buys and a minus sign for sales. Enter 0 if none are pending.",
  ],
  Remaining: [
    "Needed minus compatible pending shares. Covered means the entire trade is pending. Check means the quantity is invalid, too large or in the wrong direction.",
  ],
  "Target shares": [
    "Total whole shares intended after rebalancing in the selected starting example. Compare this with the held column to find the required change.",
  ],
  Change: ["Target shares less shares already held. A sale reduces the holding and a purchase increases it."],

  // Results, attribution and reconciliation
  "Starting equity": [
    "The value of shares plus cash before the month’s trades. This is the base for measuring the monthly return.",
    () =>
      `${money(row().start - row().start_cash)} in shares + ${money(row().start_cash)} cash = ${money(row().start)}.`,
  ],
  "Net change": [
    "Price gains or losses plus dividends, less fees. A positive figure adds to the account. A negative figure reduces it.",
  ],
  "Monthly net change": [
    "The dollar gain or loss for the whole month. Divide it by starting equity for the monthly return after costs.",
    () => {
      const r = row()
      return `${money(r.market)} from prices + ${money(r.dividends)} dividends − ${money(r.fees)} fees = ${money(r.pnl)} (${pc(r.ret, 3)}).`
    },
  ],
  "Ending equity": [
    "The month-end value of shares plus cash. It also equals starting equity plus the month’s net change.",
    equityExample,
  ],
  "Closing cash": [
    "Money left uninvested after trades, fees and any dividends. This amount is already included in ending equity.",
    () =>
      `${money(row().cash)} ÷ ${money(row().equity)} = ${pc(row().cash / row().equity)} of the account in cash.`,
  ],
  "Monthly profit and loss": [
    "Each row shows how much one stock added to or took from the account. Sum all six net changes to match the total monthly result.",
    "Buying and selling transfer money between cash and shares. Only price changes, income and fees affect profit here.",
  ],
  "Price P&L": [priceEffect, "P&L means profit and loss. This column excludes dividends and fees."],
  Dividends: [dividends],
  "Fees paid": [
    "The cost charged on this stock’s trades. The table shows a positive cost, which is deducted when calculating net change.",
  ],
  Shares: [
    "The whole shares owned at the end of the month, after trades and any stock splits. A stock can have no shares left and still show a trading fee.",
  ],
  "Month-end price": [
    "The closing price of one share on the last trading day of this month. Multiply by shares held to get the ending position value.",
  ],
  "End holding": [
    "Closing shares multiplied by the closing price. The total is the value of the stocks alone. Add closing cash for the full account value.",
    equityExample,
  ],
  "Reconcile every dollar": [
    "Check that the starting balance plus price changes and dividends, less fees, matches the value of shares and cash at month-end.",
    equityExample,
  ],
  "Opening account": [
    "Total cash and shares at the start of the month, before the new orders. This is the starting equity.",
  ],
  "Price movement": [priceEffect],
  "Closing account": [
    "Opening account plus all gains and losses after income and costs. It must equal the month-end value of all shares plus cash.",
    equityExample,
  ],
  "Check a paper statement": [
    "Compare the six closing quantities and cash to the cent. Edit a value to simulate a discrepancy. The next section pauses until all figures match.",
    "The check changes no holdings. Look for an unmatched fill, dividend or trading fee.",
  ],
  "Statement shares": [
    "Enter the whole-share count from the simulated statement. Compare it with the Shares column above.",
    (symbol) => {
      const stock = list().find((s) => s.symbol === symbol)
      return `${symbol} ends the month with ${stock.end_qty} shares worth ${money(stock.end_value)}.`
    },
  ],
  "Cash in USD": [
    "Use the cash balance alone, excluding the value of shares. The statement must match to the cent.",
    () => `The current simulated closing cash balance is ${money(row().cash)}.`,
  ],
  "What happens next?": [
    "This illustration assumes D wins two votes next month. Apply the limit to that 30% weight, use the new equity and divide by $184. Round down and subtract shares held.",
    "It illustrates a new target using an assumed ranking. No order is placed.",
  ],
  "All months by stock": [
    "This table adds each company’s dollar contributions over the entire study. It includes all months, even when a different month is selected above.",
  ],
  "Months selected": [
    "The number of months when at least one strategy gave the stock a positive target. Multiple votes in a month count only once.",
  ],
  "Price change": [priceEffect, "This column adds the dollar effects across all months."],
  Fees: [
    "Total simulated trading costs paid on the stock over the full study. These costs reduce its net contribution.",
  ],
  "Net contribution": [
    "Total price profit or loss plus dividends less fees for this stock. Adding every stock’s contribution gives the study’s total dollar change.",
  ],
}

// A single floating panel can escape horizontally scrolling tables. Move it
// inside the active dialog so it also works in the answer key's modal layer.
function help(topic, symbol = "") {
  return `<button class="help" type="button" aria-label="Explain ${symbol ? symbol + " shares" : topic}" data-help="${topic}"${symbol ? ` data-symbol="${symbol}"` : ""} aria-expanded="false"><span aria-hidden="true">?</span></button>`
}
function labelled(text, topic = text) {
  const split = text.lastIndexOf(" ") + 1
  return `${text.slice(0, split)}<span class="term">${text.slice(split)}${help(topic)}</span>`
}

// Streamlit sizes its document to the entire dashboard. Measure the part of it
// that is actually on screen, even inside a cross-origin frame.
function visibleFrame(callback) {
  if (window.self === window.top || !window.IntersectionObserver) return callback()
  const observer = new IntersectionObserver(([entry]) => {
    observer.disconnect()
    callback(entry.isIntersecting ? entry.intersectionRect : undefined)
  })
  observer.observe(document.documentElement)
}

function setupHelp() {
  const panel = document.createElement("div")
  panel.id = "help-note"
  panel.hidden = true
  panel.setAttribute("role", "tooltip")
  panel.innerHTML = "<strong></strong><p></p><p></p>"
  const [title, body, example] = panel.children
  let active, pinned, timer

  function close() {
    clearTimeout(timer)
    if (!active) return
    active.setAttribute("aria-expanded", "false")
    active.removeAttribute("aria-describedby")
    active = null
    pinned = false
    panel.hidden = true
  }

  function place(bounds) {
    if (!active) return
    if (!active.isConnected) return close()
    const anchor = active.getBoundingClientRect()
    const side = 10
    const width = document.documentElement.clientWidth
    const height = document.documentElement.clientHeight
    const top = bounds?.top ?? 0
    const bottom = bounds?.bottom ?? height
    const rect = panel.getBoundingClientRect()
    const middle = anchor.left + anchor.width / 2
    const left = Math.max(side, Math.min(middle - rect.width / 2, width - rect.width - side))
    const above = bottom - anchor.bottom < rect.height + side && anchor.top - top > bottom - anchor.bottom
    const y = above ? anchor.top - rect.height - 7 : anchor.bottom + 7
    panel.classList.toggle("above", above)
    panel.style.setProperty("--point", Math.min(rect.width - 16, Math.max(16, middle - left)) + "px")
    panel.style.left = left + "px"
    panel.style.top = Math.max(4, Math.min(y, height - rect.height - 4)) + "px"
  }

  function open(button, pin = false) {
    close()
    const key = button.dataset.help
    const [meaning, detail] = topics[key]
    title.textContent = key
    body.textContent = typeof meaning === "function" ? meaning() : meaning
    example.textContent = typeof detail === "function" ? detail(button.dataset.symbol) : detail || ""
    active = button
    pinned = pin
    const root = button.closest("dialog") || document.body
    if (panel.parentNode !== root) root.append(panel)
    panel.hidden = false
    active.setAttribute("aria-describedby", panel.id)
    active.setAttribute("aria-expanded", "true")
    place()
    visibleFrame((bounds) => {
      if (button === active && bounds) place(bounds)
    })
  }

  const trigger = (event) => event.target.closest?.("button.help")
  document.addEventListener("pointerover", (event) => {
    if (event.pointerType === "touch") return
    const button = trigger(event)
    if (button || panel.contains(event.target)) clearTimeout(timer)
    if (button && active !== button && !pinned) open(button)
  })
  document.addEventListener("pointerout", (event) => {
    if (event.pointerType === "touch" || !active || pinned) return
    if (trigger(event) === active || panel.contains(event.target)) {
      if (active.contains(event.relatedTarget) || panel.contains(event.relatedTarget)) return
      clearTimeout(timer)
      timer = setTimeout(close, 180)
    }
  })
  document.addEventListener("focusin", (event) => {
    const button = trigger(event)
    if (button && button.matches(":focus-visible") && active !== button) open(button)
  })
  document.addEventListener("focusout", (event) => {
    if (active && event.target === active && !panel.contains(event.relatedTarget)) close()
  })
  document.addEventListener("click", (event) => {
    const button = trigger(event)
    if (button) {
      if (active === button && pinned) close()
      else open(button, true)
    } else if (!panel.contains(event.target)) close()
  })
  document.addEventListener("keydown", (event) => {
    if (active && event.key === "Escape") {
      event.preventDefault()
      close()
    }
  })
  document.addEventListener(
    "scroll",
    (event) => {
      if (!active || panel.contains(event.target)) return
      if (event.target === document) place()
      else if (event.target.contains(active)) {
        if (active.matches(":focus-visible")) place()
        else close()
      }
    },
    true,
  )
  window.addEventListener("resize", close)
  window.addEventListener("blur", close)
  $("dialog").addEventListener("close", close)
  return close
}
const closeHelp = setupHelp()
$("startingLabel").insertAdjacentHTML("beforeend", help("Starting point"))
$("basketLabel").insertAdjacentHTML("beforeend", help("Example"))
$("monthLabel").insertAdjacentHTML("beforeend", help("Holding month"))
