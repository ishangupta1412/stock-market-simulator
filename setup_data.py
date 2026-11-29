"""
setup_data.py - Creates clean sample market data (8 stocks, 15 days of prices, demo user).
Run directly with: python setup_data.py
"""

import random
from datetime import datetime, timedelta

import data_handler

STOCKS = [
    ["AST", "Aether Systems", "Tech"],
    ["NVA", "Nova Dynamics", "Tech"],
    ["ZNR", "Zenith Retail", "Retail"],
    ["VRD", "Verdant Energy", "Energy"],
    ["CRV", "Crestline Bank", "Finance"],
    ["HZN", "Horizon Pharma", "Health"],
    ["SLV", "Silverline Motors", "Auto"],
    ["PLS", "Pulse Media", "Media"],
]

START_PRICES = {
    "AST": 450.0,
    "NVA": 720.0,
    "ZNR": 310.0,
    "VRD": 540.0,
    "CRV": 610.0,
    "HZN": 890.0,
    "SLV": 420.0,
    "PLS": 195.0,
}


def create_default_data(days=15):
    """Populate data/ with 8 stocks, `days` days of prices, and a demo account."""
    random.seed(42)  # fixed seed so sample prices are predictable
    data_handler.ensure_data_files()
    data_handler.write_rows(data_handler.STOCKS_FILE, ["symbol", "company", "sector"], STOCKS)

    start_date = datetime(2026, 1, 1)
    price_rows = []
    current_prices = dict(START_PRICES)

    for day in range(days):
        date_str = (start_date + timedelta(days=day)).strftime("%Y-%m-%d")
        for sym in START_PRICES:
            if day > 0:
                change = random.uniform(-0.04, 0.045)
                current_prices[sym] = max(1.0, round(current_prices[sym] * (1 + change), 2))
            price_rows.append([date_str, sym, current_prices[sym]])

    data_handler.write_rows(data_handler.PRICES_FILE, ["date", "symbol", "price"], price_rows)
    data_handler.write_rows(data_handler.USERS_FILE, ["username", "balance"], [["demo", 100000.0]])
    data_handler.write_rows(data_handler.HOLDINGS_FILE, ["username", "symbol", "quantity", "avg_price"], [])
    data_handler.write_rows(
        data_handler.TRANSACTIONS_FILE,
        ["date", "username", "type", "symbol", "quantity", "price", "total"],
        [],
    )


if __name__ == "__main__":
    create_default_data()
    print("Sample data created in data/ (user: demo, balance: Rs 100000.00).")
