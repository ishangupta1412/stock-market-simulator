"""
main.py - Console menu and user interaction for the Stock Market Simulator.
Run with: python main.py
"""

import analysis
import data_handler
import setup_data
import trading

STARTING_BALANCE = 100000.0


def read_int(prompt):
    """Keep asking until the user enters a valid whole number."""
    while True:
        try:
            return int(input(prompt).strip())
        except ValueError:
            print("Please enter a valid whole number.")


def read_word(prompt):
    """Keep asking until the user enters non-empty text."""
    while True:
        text = input(prompt).strip()
        if text != "":
            return text
        print("Input cannot be empty.")


def show_market():
    """Display all stocks and their current prices."""
    stocks = data_handler.load_stocks()
    if len(stocks) == 0:
        print("Market is empty.")
        return

    print("\nMarket Date:", data_handler.get_market_date())
    print("Symbol   Company                Sector       Price (Rs)")
    print("-" * 55)
    for s in stocks:
        price = data_handler.get_current_price(s["symbol"])
        if price is None:
            price_str = "N/A"
        else:
            price_str = str(price)
        print(s["symbol"].ljust(9) + s["company"].ljust(23) + s["sector"].ljust(13) + price_str)


def show_portfolio(username):
    """Display user's holdings and account summary."""
    rows = trading.get_portfolio(username)
    if len(rows) == 0:
        print("You do not own any stocks yet.")
    else:
        print("\nSym   Qty   Avg       Now       Value      P/L        Return")
        print("-" * 62)
        for r in rows:
            print(
                r["symbol"].ljust(6)
                + str(r["quantity"]).ljust(6)
                + str(r["avg_price"]).ljust(10)
                + str(r["current_price"]).ljust(10)
                + str(r["value"]).ljust(11)
                + str(r["profit"]).ljust(11)
                + str(r["percent"]) + "%"
            )

    t = trading.get_account_totals(username)
    print(
        "\nCash: Rs " + str(t["cash"])
        + " | Invested: Rs " + str(t["invested"])
        + " | Total Account: Rs " + str(t["account"])
        + " | Trades: " + str(t["trades"])
    )


def show_history(username):
    """Display user's transaction log, with optional symbol filter."""
    symbol_filter = input("Filter by symbol (Enter for all): ").strip().upper()
    all_records = data_handler.load_transactions(username)

    records = []
    for r in all_records:
        if symbol_filter == "" or r["symbol"] == symbol_filter:
            records.append(r)

    if len(records) == 0:
        print("No matching transactions.")
        return

    print("\nDate         Type   Sym   Qty   Price     Total")
    print("-" * 52)
    for r in records:
        print(
            r["date"].ljust(13)
            + r["type"].ljust(7)
            + r["symbol"].ljust(6)
            + str(r["quantity"]).ljust(6)
            + str(r["price"]).ljust(10)
            + str(r["total"])
        )


def print_menu(user):
    print("\n" + "=" * 50)
    print("  STOCK MARKET SIMULATOR (Virtual Money)")
    if user is not None:
        totals = trading.get_account_totals(user)
        print("  User: " + user + " | Cash: Rs " + str(totals["cash"]) + " | Total: Rs " + str(totals["account"]))
    else:
        print("  Not logged in (choose 1 or 2)")
    print("=" * 50)
    print(" 1. Create new user          7. Show my portfolio")
    print(" 2. Load saved user          8. Stock Buy/Sell signal")
    print(" 3. Show market              9. Rank stocks (return & risk)")
    print(" 4. Simulate next day       10. Portfolio risk check (40% rule)")
    print(" 5. Buy stocks              11. Transaction history")
    print(" 6. Sell stocks             12. Save TXT report")
    print("                            13. Exit")


def main():
    data_handler.ensure_data_files()
    if len(data_handler.load_stocks()) == 0:
        setup_data.create_default_data()

    current_user = None
    while True:
        print_menu(current_user)
        choice = read_int("Enter choice (1-13): ")

        if choice == 13:
            print("Goodbye!")
            break
        elif choice == 1:
            name = read_word("New username: ")
            if data_handler.find_user(name) is not None:
                print("User already exists. Use option 2 to load.")
            else:
                data_handler.save_user_balance(name, STARTING_BALANCE)
                current_user = name
                print("Created '" + name + "' with Rs " + str(STARTING_BALANCE) + ".")
        elif choice == 2:
            name = read_word("Username to load: ")
            saved = data_handler.find_user(name)
            if saved is not None:
                current_user = saved
                print("Welcome back, " + saved + "!")
            else:
                print("User not found.")
        elif choice == 3:
            show_market()
        elif choice == 4:
            new_date, changes = data_handler.simulate_next_day()
            print("\nSimulated Day:", new_date)
            for sym, old_p, new_p in changes:
                pct = round(((new_p - old_p) / old_p) * 100, 2)
                print("  " + sym.ljust(6) + str(old_p) + " -> " + str(new_p) + " (" + str(pct) + "%)")
        elif choice >= 5 and choice <= 12:
            if current_user is None:
                print("Please create (1) or load (2) a user first.")
                continue

            if choice == 5:
                sym = read_word("Stock symbol: ")
                qty = read_int("Quantity: ")
                ok, msg = trading.buy_stock(current_user, sym, qty)
                print(msg)
            elif choice == 6:
                sym = read_word("Stock symbol: ")
                qty = read_int("Quantity: ")
                ok, msg = trading.sell_stock(current_user, sym, qty)
                print(msg)
            elif choice == 7:
                show_portfolio(current_user)
            elif choice == 8:
                sym = read_word("Stock symbol: ").upper()
                if data_handler.find_stock(sym) is None:
                    print("Unknown stock '" + sym + "'.")
                else:
                    sig, reason = analysis.get_signal(sym)
                    print(sym + " -> " + sig + ": " + reason)
            elif choice == 9:
                by_ret, by_risk = analysis.rank_stocks()
                print("\nTop Return %:")
                for sym, val in by_ret:
                    print("  " + sym.ljust(6) + str(val) + "%")
                print("\nHighest Volatility (Risk):")
                for sym, val in by_risk:
                    print("  " + sym.ljust(6) + str(val) + "%")
            elif choice == 10:
                print("\nRisk Check (40% Rule):")
                for msg in analysis.check_risk(current_user):
                    print(" -", msg)
            elif choice == 11:
                show_history(current_user)
            elif choice == 12:
                path = analysis.save_summary_report(current_user)
                print("Report saved to", path)
        else:
            print("Choose a number between 1 and 13.")


if __name__ == "__main__":
    main()
