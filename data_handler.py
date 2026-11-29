"""
data_handler.py - Reads and writes all CSV files in the data/ folder.
Uses only basic Python: lists, dictionaries, loops, and the csv module.
"""

import csv
import os
import random
from datetime import datetime, timedelta

DATA_DIR = "data"
STOCKS_FILE = os.path.join(DATA_DIR, "stocks.csv")
PRICES_FILE = os.path.join(DATA_DIR, "prices.csv")
USERS_FILE = os.path.join(DATA_DIR, "users.csv")
HOLDINGS_FILE = os.path.join(DATA_DIR, "holdings.csv")
TRANSACTIONS_FILE = os.path.join(DATA_DIR, "transactions.csv")


def ensure_data_files():
    """Create the data/ folder and empty CSVs with headers if missing."""
    os.makedirs(DATA_DIR, exist_ok=True)
    headers = {
        STOCKS_FILE: ["symbol", "company", "sector"],
        PRICES_FILE: ["date", "symbol", "price"],
        USERS_FILE: ["username", "balance"],
        HOLDINGS_FILE: ["username", "symbol", "quantity", "avg_price"],
        TRANSACTIONS_FILE: ["date", "username", "type", "symbol", "quantity", "price", "total"],
    }
    for path in headers:
        if not os.path.exists(path):
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(headers[path])


def read_rows(file_path):
    """Return all rows from a CSV file as a list of dictionaries."""
    if not os.path.exists(file_path):
        return []
    with open(file_path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            rows.append(row)
        return rows


def write_rows(file_path, header, rows):
    """Overwrite a CSV file with a header and a list of row lists."""
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def append_row(file_path, row):
    """Add one row to the end of a CSV file."""
    ensure_data_files()
    with open(file_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(row)


# --- Stocks & Prices ---

def load_stocks():
    """Return list of all stocks."""
    stocks = []
    for row in read_rows(STOCKS_FILE):
        stocks.append({
            "symbol": row["symbol"].strip().upper(),
            "company": row["company"].strip(),
            "sector": row["sector"].strip(),
        })
    return stocks


def find_stock(symbol):
    """Find one stock dictionary by symbol, or return None."""
    symbol = symbol.strip().upper()
    for stock in load_stocks():
        if stock["symbol"] == symbol:
            return stock
    return None


def load_price_history(symbol):
    """Return sorted list of (date, price) tuples for a stock."""
    symbol = symbol.strip().upper()
    history = []
    for row in read_rows(PRICES_FILE):
        if row["symbol"].strip().upper() == symbol:
            history.append((row["date"].strip(), float(row["price"])))
    history.sort()
    return history


def get_current_price(symbol):
    """Return the latest price of a stock, or None if no prices exist."""
    history = load_price_history(symbol)
    if len(history) == 0:
        return None
    return history[-1][1]


def get_market_date():
    """Return the latest date in prices.csv, or today's date."""
    newest = ""
    for row in read_rows(PRICES_FILE):
        date_text = row["date"].strip()
        if date_text > newest:
            newest = date_text
    if newest == "":
        return datetime.today().strftime("%Y-%m-%d")
    return newest


def simulate_next_day():
    """Move every stock's price randomly between -5% and +5% for the next day."""
    current_date = datetime.strptime(get_market_date(), "%Y-%m-%d")
    next_date = (current_date + timedelta(days=1)).strftime("%Y-%m-%d")

    changes = []
    for stock in load_stocks():
        symbol = stock["symbol"]
        old_price = get_current_price(symbol)
        if old_price is None:
            continue
        percent_change = random.uniform(-0.05, 0.05)
        new_price = round(old_price * (1 + percent_change), 2)
        if new_price < 1.0:
            new_price = 1.0
        append_row(PRICES_FILE, [next_date, symbol, new_price])
        changes.append((symbol, old_price, new_price))
    return next_date, changes


# --- Users ---

def load_users():
    """Return dictionary of {username: cash_balance}."""
    users = {}
    for row in read_rows(USERS_FILE):
        users[row["username"].strip()] = float(row["balance"])
    return users


def find_user(name):
    """Find a user ignoring upper/lower case, or return None."""
    clean_name = name.strip().lower()
    for saved_name in load_users():
        if saved_name.lower() == clean_name:
            return saved_name
    return None


def save_user_balance(name, balance):
    """Create or update a user's cash balance."""
    users = load_users()
    users[name] = round(balance, 2)
    rows = []
    for username in users:
        rows.append([username, users[username]])
    write_rows(USERS_FILE, ["username", "balance"], rows)


# --- Holdings & Transactions ---

def load_holdings(username):
    """Return {symbol: {'quantity': int, 'avg_price': float}} for one user."""
    holdings = {}
    for row in read_rows(HOLDINGS_FILE):
        if row["username"].strip() == username:
            sym = row["symbol"].strip().upper()
            holdings[sym] = {
                "quantity": int(row["quantity"]),
                "avg_price": float(row["avg_price"]),
            }
    return holdings


def save_user_holdings(username, user_holdings):
    """Update holdings.csv for one user while keeping other users intact."""
    all_rows = []
    for row in read_rows(HOLDINGS_FILE):
        if row["username"].strip() != username:
            all_rows.append([row["username"], row["symbol"], row["quantity"], row["avg_price"]])

    for symbol in user_holdings:
        data = user_holdings[symbol]
        all_rows.append([username, symbol, data["quantity"], data["avg_price"]])

    write_rows(HOLDINGS_FILE, ["username", "symbol", "quantity", "avg_price"], all_rows)


def load_transactions(username):
    """Return list of all transactions for one user."""
    records = []
    for row in read_rows(TRANSACTIONS_FILE):
        if row["username"].strip() == username:
            records.append({
                "date": row["date"].strip(),
                "type": row["type"].strip().upper(),
                "symbol": row["symbol"].strip().upper(),
                "quantity": int(row["quantity"]),
                "price": float(row["price"]),
                "total": float(row["total"]),
            })
    return records


def add_transaction(username, trade_type, symbol, quantity, price, total):
    """Append one BUY or SELL record to transactions.csv."""
    row = [
        get_market_date(),
        username,
        trade_type,
        symbol,
        quantity,
        round(price, 2),
        round(total, 2),
    ]
    append_row(TRANSACTIONS_FILE, row)
