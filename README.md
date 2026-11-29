# Stock Market Simulator

A lightweight, modular Python console-based stock market simulation engine developed for Computational Thinking (First Semester). Built entirely using Python's standard library with zero third-party dependencies.

---

## Overview

The simulator models stock price movements, multi-user portfolios, trading execution with strict validation, technical moving-average indicators, and portfolio risk management rules.

### Key Capabilities
- **Zero External Dependencies**: Operates exclusively with Python standard libraries (`csv`, `os`, `random`, `datetime`, `unittest`).
- **Transactional Integrity**: "Validate first, update later" pattern prevents negative balances, overselling, and orphaned state.
- **Dynamic Market Engine**: Generates deterministic and randomized price fluctuations (`-5%` to `+5%` per simulated day).
- **Technical Analysis**: 5-day vs. 10-day moving average crossover signals, return percentage ranking, and annualized volatility calculation.
- **Risk Management**: Enforces a 40% single-stock / sector concentration risk limit with real-time portfolio warnings.
- **Full Test Coverage**: Built-in test suite covering trading mechanics, mathematical averages, and state persistence.

---

## Project Structure

```
├── main.py              # CLI entry point, navigation menu, and table formatting
├── trading.py           # Trade execution logic, weighted average pricing, and P/L
├── analysis.py          # Technical indicators (SMA), volatility ranking, risk checks
├── data_handler.py      # CSV persistence layer and daily price simulation
├── setup_data.py        # Database seed generator (8 default stocks, historical prices)
├── test_project.py      # Unit test suite verifying core business logic
├── start.bat            # Windows one-click launch script
├── data/                # CSV persistence store (stocks, prices, holdings, etc.)
├── docs/                # Project presentation slides and formal report
└── reports/             # Generated TXT portfolio summaries and audit trails
```

### Module Responsibilities

| File | Primary Responsibility | Core Concepts Used |
| :--- | :--- | :--- |
| `main.py` | Interactive console menu and UI presentation | Flow control, input validation, string formatting |
| `trading.py` | Buy/sell validation, portfolio tracking, and P/L | Dictionaries, lists, error tuple returns `(ok, msg)` |
| `analysis.py` | Technical indicators, performance metrics, risk guardrails | Windowed averages, lambda sorting, report generation |
| `data_handler.py` | Centralized I/O operations for CSV records | `csv.DictReader`, `csv.writer`, state isolation |
| `setup_data.py` | Generates initial stocks, 15-day price history, demo user | `datetime.timedelta`, pseudo-random distributions |
| `test_project.py` | Verification suite validating 9 critical paths | `unittest.TestCase`, test assertions |

---

## Getting Started

### Prerequisites
- Python 3.8 or higher installed on your system.

### Quick Start

1. **(Optional) Seed / Reset Simulation Data**
   ```bash
   python setup_data.py
   ```
   *Generates 8 sample stocks, 15 days of historical price history, and a default `demo` account with ₹100,000 balance.*

2. **Launch the Simulator**
   ```bash
   python main.py
   ```
   *On Windows, you can also double-click `start.bat`.*

3. **Run Unit Tests**
   ```bash
   python test_project.py
   ```

---

## Technical Reference & Architecture

1. **Separation of Concerns**: All file persistence is isolated inside `data_handler.py`. Trading logic and analysis modules remain pure and testable without direct file mutation.
2. **Weighted Average Buy Price**:
   $$\text{Average Price} = \frac{(\text{Existing Quantity} \times \text{Existing Avg Price}) + (\text{New Quantity} \times \text{New Price})}{\text{Existing Quantity} + \text{New Quantity}}$$
3. **Trend Following Signal**:
   - Short-term signal: 5-day Simple Moving Average (SMA)
   - Long-term signal: 10-day Simple Moving Average (SMA)
   - Rule: $\text{SMA}_5 > \text{SMA}_{10} \implies \text{BUY}$; $\text{SMA}_5 < \text{SMA}_{10} \implies \text{SELL}$.
4. **40% Portfolio Risk Guardrail**: Computes concentration percentage across asset holdings. If any individual stock exceeds 40% of the total invested value, a risk warning is triggered before additional purchases.
