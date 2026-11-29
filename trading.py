"""
trading.py - Handles buying, selling, portfolio calculations, and account totals.
Rule: Always check everything BEFORE changing balance or holdings.
"""

import data_handler


def buy_stock(username, symbol, quantity):
    """Buy shares if valid. Returns (True/False, message)."""
    symbol = symbol.strip().upper()
    if data_handler.find_stock(symbol) is None:
        return False, "Unknown stock '" + symbol + "'."
    if quantity <= 0:
        return False, "Quantity must be greater than zero."

    price = data_handler.get_current_price(symbol)
    if price is None:
        return False, "No price available for " + symbol + "."

    users = data_handler.load_users()
    if username not in users:
        return False, "User not found."

    balance = users[username]
    total_cost = round(price * quantity, 2)
    if total_cost > balance:
        return False, "Insufficient balance. Need Rs " + str(total_cost) + ", have Rs " + str(round(balance, 2)) + "."

    data_handler.save_user_balance(username, balance - total_cost)

    holdings = data_handler.load_holdings(username)
    if symbol in holdings:
        old_qty = holdings[symbol]["quantity"]
        old_avg = holdings[symbol]["avg_price"]
        new_qty = old_qty + quantity
        new_avg = round((old_qty * old_avg + quantity * price) / new_qty, 2)
        holdings[symbol] = {"quantity": new_qty, "avg_price": new_avg}
    else:
        holdings[symbol] = {"quantity": quantity, "avg_price": price}

    data_handler.save_user_holdings(username, holdings)
    data_handler.add_transaction(username, "BUY", symbol, quantity, price, total_cost)
    return True, "Bought " + str(quantity) + " " + symbol + " @ Rs " + str(price) + " (Total: Rs " + str(total_cost) + ")."


def sell_stock(username, symbol, quantity):
    """Sell shares if valid. Returns (True/False, message)."""
    symbol = symbol.strip().upper()
    if data_handler.find_stock(symbol) is None:
        return False, "Unknown stock '" + symbol + "'."
    if quantity <= 0:
        return False, "Quantity must be greater than zero."

    holdings = data_handler.load_holdings(username)
    if symbol not in holdings:
        return False, "You only own 0 share(s) of " + symbol + "."
    owned = holdings[symbol]["quantity"]
    if owned < quantity:
        return False, "You only own " + str(owned) + " share(s) of " + symbol + "."

    price = data_handler.get_current_price(symbol)
    if price is None:
        return False, "No price available for " + symbol + "."

    users = data_handler.load_users()
    balance = users[username]
    total_earned = round(price * quantity, 2)

    data_handler.save_user_balance(username, balance + total_earned)

    holdings[symbol]["quantity"] = owned - quantity
    if holdings[symbol]["quantity"] == 0:
        del holdings[symbol]

    data_handler.save_user_holdings(username, holdings)
    data_handler.add_transaction(username, "SELL", symbol, quantity, price, total_earned)
    return True, "Sold " + str(quantity) + " " + symbol + " @ Rs " + str(price) + " (Received: Rs " + str(total_earned) + ")."


def get_portfolio(username):
    """Return a list of holding dictionaries with current value and profit/loss."""
    holdings = data_handler.load_holdings(username)
    portfolio = []

    for symbol in sorted(holdings):
        qty = holdings[symbol]["quantity"]
        avg_price = holdings[symbol]["avg_price"]
        now_price = data_handler.get_current_price(symbol)
        if now_price is None:
            now_price = avg_price

        stock_info = data_handler.find_stock(symbol)
        if stock_info is not None:
            company = stock_info["company"]
            sector = stock_info["sector"]
        else:
            company = symbol
            sector = "-"

        invested = round(qty * avg_price, 2)
        value = round(qty * now_price, 2)
        profit = round(value - invested, 2)
        if invested > 0:
            pct = round((profit / invested) * 100, 2)
        else:
            pct = 0.0

        portfolio.append({
            "symbol": symbol,
            "company": company,
            "sector": sector,
            "quantity": qty,
            "avg_price": avg_price,
            "current_price": now_price,
            "invested": invested,
            "value": value,
            "profit": profit,
            "percent": pct,
        })
    return portfolio


def get_account_totals(username):
    """Return summary totals for the user's account."""
    rows = get_portfolio(username)
    invested = 0.0
    value = 0.0
    for row in rows:
        invested = invested + row["invested"]
        value = value + row["value"]

    invested = round(invested, 2)
    value = round(value, 2)
    profit = round(value - invested, 2)
    if invested > 0:
        pct = round((profit / invested) * 100, 2)
    else:
        pct = 0.0

    users = data_handler.load_users()
    if username in users:
        cash = users[username]
    else:
        cash = 0.0

    trades = len(data_handler.load_transactions(username))

    return {
        "invested": invested,
        "value": value,
        "profit": profit,
        "percent": pct,
        "cash": round(cash, 2),
        "account": round(cash + value, 2),
        "trades": trades,
    }
