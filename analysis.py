"""
analysis.py - Moving average signals, stock rankings, 40% risk check, and TXT report.
"""

import os

import data_handler
import trading


def get_prices_only(symbol):
    """Return a plain list of prices for one stock (oldest to newest)."""
    prices = []
    for item in data_handler.load_price_history(symbol):
        prices.append(item[1])
    return prices


def moving_average(prices, window):
    """Return the average of the last `window` prices, or None if too few."""
    if len(prices) < window:
        return None
    total = 0.0
    for price in prices[-window:]:
        total = total + price
    return round(total / window, 2)


def get_signal(symbol):
    """Compare 5-day vs 10-day moving average to give Buy / Sell / Hold."""
    prices = get_prices_only(symbol)
    short_ma = moving_average(prices, 5)
    long_ma = moving_average(prices, 10)

    if short_ma is None or long_ma is None:
        return "Not enough data", "Need at least 10 days of prices."
    if short_ma > long_ma:
        return "Buy", "5-day avg (" + str(short_ma) + ") > 10-day avg (" + str(long_ma) + ") -> rising trend."
    if short_ma < long_ma:
        return "Sell", "5-day avg (" + str(short_ma) + ") < 10-day avg (" + str(long_ma) + ") -> falling trend."
    return "Hold", "Both averages are equal (" + str(short_ma) + ")."


def get_stock_metrics(symbol):
    """Return (period_return_pct, volatility_pct) for one stock."""
    prices = get_prices_only(symbol)
    if len(prices) < 2 or prices[0] == 0:
        return None, None

    total_return = round((prices[-1] - prices[0]) / prices[0] * 100, 2)

    move_sum = 0.0
    move_count = 0
    for i in range(1, len(prices)):
        prev_price = prices[i - 1]
        if prev_price != 0:
            change = abs((prices[i] - prev_price) / prev_price * 100)
            move_sum = move_sum + change
            move_count = move_count + 1

    if move_count > 0:
        volatility = round(move_sum / move_count, 2)
    else:
        volatility = 0.0

    return total_return, volatility


def rank_stocks():
    """Return all stocks sorted by return % (best first) and volatility (highest first)."""
    ret_pairs = []
    vol_pairs = []

    for stock in data_handler.load_stocks():
        sym = stock["symbol"]
        ret, vol = get_stock_metrics(sym)
        if ret is not None:
            # Put number first in tuple so .sort(reverse=True) sorts by number
            ret_pairs.append((ret, sym))
            vol_pairs.append((vol, sym))

    ret_pairs.sort(reverse=True)
    vol_pairs.sort(reverse=True)

    by_return = []
    for pair in ret_pairs:
        by_return.append((pair[1], pair[0]))

    by_risk = []
    for pair in vol_pairs:
        by_risk.append((pair[1], pair[0]))

    return by_return, by_risk


def check_risk(username):
    """Warn if any single stock or sector is more than 40% of invested value."""
    rows = trading.get_portfolio(username)
    if len(rows) == 0:
        return ["No stocks owned yet."]

    total_value = 0.0
    for row in rows:
        total_value = total_value + row["value"]

    if total_value == 0:
        return ["Portfolio value is zero."]

    warnings = []
    sector_totals = {}

    for row in rows:
        share = round((row["value"] / total_value) * 100, 2)
        if share > 40:
            warnings.append("WARNING: " + row["symbol"] + " is " + str(share) + "% of portfolio (limit 40%).")

        sector = row["sector"]
        if sector in sector_totals:
            sector_totals[sector] = sector_totals[sector] + row["value"]
        else:
            sector_totals[sector] = row["value"]

    for sector in sector_totals:
        share = round((sector_totals[sector] / total_value) * 100, 2)
        if share > 40:
            warnings.append("WARNING: Sector " + sector + " is " + str(share) + "% of portfolio (limit 40%).")

    if len(warnings) == 0:
        warnings.append("OK: Portfolio is well diversified (all stocks and sectors <= 40%).")
    return warnings


def save_summary_report(username):
    """Save a plain-text account summary to reports/summary_<username>.txt."""
    os.makedirs("reports", exist_ok=True)
    totals = trading.get_account_totals(username)
    rows = trading.get_portfolio(username)

    lines = [
        "STOCK MARKET SIMULATOR - SUMMARY REPORT",
        "=" * 45,
        "User          : " + username,
        "Market Date   : " + data_handler.get_market_date(),
        "Cash Balance  : Rs " + str(totals["cash"]),
        "Invested      : Rs " + str(totals["invested"]),
        "Current Value : Rs " + str(totals["value"]),
        "Profit / Loss : Rs " + str(totals["profit"]) + " (" + str(totals["percent"]) + "%)",
        "Account Value : Rs " + str(totals["account"]),
        "Total Trades  : " + str(totals["trades"]),
        "",
        "HOLDINGS",
        "-" * 45,
    ]

    if len(rows) == 0:
        lines.append("No stocks owned.")
    else:
        for r in rows:
            lines.append(
                r["symbol"] + " | Qty: " + str(r["quantity"])
                + " | Avg: " + str(r["avg_price"])
                + " | Now: " + str(r["current_price"])
                + " | P/L: " + str(r["profit"]) + " (" + str(r["percent"]) + "%)"
            )

    lines.append("")
    lines.append("RISK CHECK")
    lines.append("-" * 45)
    for warning in check_risk(username):
        lines.append(warning)

    path = os.path.join("reports", "summary_" + username + ".txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return path
