<div align="center">

<img src="./assets/logo.jpg" alt="Stock Market Simulator Logo" width="180" />

# Stock Market Simulator

### Modular Console-Based Virtual Trading & Quantitative Analysis Engine
*A zero-dependency Python trading simulator featuring deterministic & stochastic market simulation, 5-day vs. 10-day SMA crossover signals, weighted-average cost basis accounting, 40% concentration risk guardrails, and isolated CSV persistence.*

<br/>

[![CI](https://github.com/ishangupta1412/stock-market-simulator/actions/workflows/ci.yml/badge.svg)](https://github.com/ishangupta1412/stock-market-simulator/actions/workflows/ci.yml)
[![Tests](https://img.shields.io/badge/tests-9%20passed-10b981.svg?style=flat-square&logo=python&logoColor=white)](./test_project.py)
[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-3776ab.svg?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](./LICENSE)

<br/>

[**Overview**](#overview) &nbsp;•&nbsp;
[**System Architecture**](#system-architecture) &nbsp;•&nbsp;
[**Core Algorithms**](#core-engineering--algorithms) &nbsp;•&nbsp;
[**CLI Reference**](#cli-menu-reference) &nbsp;•&nbsp;
[**Project Structure**](#project-structure) &nbsp;•&nbsp;
[**Tech Stack**](#technologies--tech-stack) &nbsp;•&nbsp;
[**Quickstart**](#quickstart--testing) &nbsp;•&nbsp;
[**Contributing**](./CONTRIBUTING.md)

</div>

---

## Overview

**Stock Market Simulator** provides a self-contained, offline environment for simulating equity trading, portfolio valuation, and rule-based technical analysis without external packages or network APIs.

### Engineering Highlights
- **Zero External Dependencies**: Built exclusively with Python's standard library (`csv`, `os`, `random`, `datetime`, `unittest`, `tempfile`).
- **Strict Separation of Concerns**: UI (`main.py`), domain logic (`trading.py`, `analysis.py`), and CSV persistence (`data_handler.py`) are cleanly decoupled.
- **Transactional Integrity**: Orders follow a *validate-first, mutate-later* pattern so rejected trades never leave partial or corrupt state.
- **Automated Test Isolation**: Every unit test executes inside an ephemeral `tempfile.TemporaryDirectory()`, keeping workspace `data/` untouched.

---

## System Architecture

The application follows a layered modular architecture where `data_handler.py` acts as the single persistence gateway for all five CSV tables:

```mermaid
flowchart TD
    UI["main.py<br/>CLI Menu, Input Validation &amp; Table Rendering"]

    subgraph Domain ["Domain Engines"]
        TR["trading.py<br/>Order Validation, Weighted Avg Cost &amp; P/L"]
        AN["analysis.py<br/>SMA Signals, Volatility, Rankings &amp; 40% Risk Check"]
    end

    DH["data_handler.py<br/>Single CSV Persistence Gateway &amp; Day Simulator"]
    SD["setup_data.py<br/>Market Bootstrapper (8 Stocks, 15 Days)"]

    subgraph Storage ["CSV Storage (data/)"]
        CSV1["stocks.csv"]
        CSV2["prices.csv"]
        CSV3["users.csv"]
        CSV4["holdings.csv"]
        CSV5["transactions.csv"]
    end

    REP["reports/summary_&lt;user&gt;.txt<br/>Account Summary Export"]

    UI -->|"buy / sell / portfolio"| TR
    UI -->|"signals / rank / risk"| AN
    UI -->|"market / simulate / users"| DH
    UI -.->|"auto-bootstrap if empty"| SD

    TR --> DH
    AN --> TR
    AN --> DH
    AN -->|"export"| REP
    SD --> DH
    DH <--> Storage
```

---

## Core Engineering & Algorithms

### 1. Validate-First Order Execution (`trading.py`)
Every `BUY` and `SELL` order must pass all precondition checks before any cash balance, holding, or transaction row is modified:
- Symbol exists in `stocks.csv` and has a valid price in `prices.csv`
- Quantity is a positive integer (`qty > 0`)
- Sufficient cash balance for `BUY` (`price * qty <= balance`) or sufficient owned shares for `SELL` (`qty <= owned`)
- Full liquidation (`qty == 0` remaining) automatically removes the holding entry

### 2. Weighted Average Cost Basis
Accumulating shares across multiple price points updates the holding's cost basis via:

$$\text{New Avg Price} = \frac{(\text{Old Qty} \times \text{Old Avg}) + (\text{New Qty} \times \text{Execution Price})}{\text{Old Qty} + \text{New Qty}}$$

### 3. Moving Average Crossover Signal (`analysis.py`)
Evaluates short-term momentum against medium-term trend using 5-day and 10-day Simple Moving Averages (SMA):
- **Buy**: $\text{SMA}_5 > \text{SMA}_{10}$ (short-term upward momentum)
- **Sell**: $\text{SMA}_5 < \text{SMA}_{10}$ (short-term downward momentum)
- **Hold**: $\text{SMA}_5 = \text{SMA}_{10}$
- **Insufficient Data**: Gracefully returns `"Not enough data"` when fewer than 10 trading days exist.

### 4. Return, Volatility & 40% Concentration Guardrail
- **Period Return (%)**: $\frac{P_{\text{latest}} - P_{\text{initial}}}{P_{\text{initial}}} \times 100$
- **Daily Volatility (%)**: Mean absolute daily percentage move across the available price series.
- **40% Risk Rule**: Audits both **individual equity weight** and **sector weight** against total invested portfolio value, emitting explicit warnings whenever exposure exceeds `40%`.

---

## CLI Menu Reference

| # | Action | Module | Description |
| --- | --- | --- | --- |
| `1` | Create new user | `main.py` | Registers an account with `Rs 100,000.00` virtual cash |
| `2` | Load saved user | `main.py` | Case-insensitive lookup in `data/users.csv` |
| `3` | Show market | `data_handler.py` | Lists all 8 equities, sectors, and latest prices |
| `4` | Simulate next day | `data_handler.py` | Advances date by 1 day with `-5%` to `+5%` price moves (`min Rs 1.00`) |
| `5` | Buy stocks | `trading.py` | Executes validated `BUY` order and updates weighted avg price |
| `6` | Sell stocks | `trading.py` | Executes validated `SELL` order and credits cash balance |
| `7` | Show my portfolio | `trading.py` | Displays holdings, avg buy, current value, P/L, and return % |
| `8` | Stock Buy/Sell signal | `analysis.py` | Computes 5-day vs. 10-day SMA signal with rationale |
| `9` | Rank stocks | `analysis.py` | Ranks all stocks by Period Return % and Daily Volatility % |
| `10` | Portfolio risk check | `analysis.py` | Evaluates 40% single-stock and sector concentration limits |
| `11` | Transaction history | `data_handler.py` | Displays `BUY`/`SELL` ledger with optional symbol filter |
| `12` | Save TXT report | `analysis.py` | Writes formatted account summary to `reports/summary_<user>.txt` |
| `13` | Exit | `main.py` | Terminates the CLI session cleanly |

---

## Project Structure

```text
stock-market-simulator/
├── .github/
│   └── workflows/
│       └── ci.yml                  # Cross-platform CI (Ubuntu/Windows, Python 3.10-3.12)
├── assets/
│   └── logo.jpg                    # Project logo
├── data/
│   ├── stocks.csv                  # Listed equities (symbol, company, sector)
│   ├── prices.csv                  # Historical & simulated daily prices (YYYY-MM-DD)
│   ├── users.csv                   # Virtual cash balances
│   ├── holdings.csv                # Active user positions & weighted avg prices
│   └── transactions.csv            # Immutable BUY/SELL ledger
├── docs/                           # Project report (DOCX/PDF) & presentation deck (PPTX)
├── reports/                        # Generated account summary TXT reports
├── main.py                         # CLI menu loop, input validation & table formatting
├── data_handler.py                 # CSV persistence gateway & next-day simulator
├── trading.py                      # Order validation, cost basis & portfolio valuation
├── analysis.py                     # Moving averages, volatility, rankings, risk & TXT export
├── setup_data.py                   # Sample market & demo account generator
├── test_project.py                 # 9 isolated unittest cases
├── start.bat                       # Windows one-click launcher
├── CONTRIBUTING.md                 # Architecture & contribution guidelines
├── LICENSE                         # MIT License
└── README.md
```

---

## Technologies & Tech Stack

<p align="center">
  <img src="https://user-images.githubusercontent.com/74038190/212257472-08e52665-c503-4bd9-aa20-f5a4dae769b5.gif" width="65" alt="Python" />
  &nbsp;&nbsp;
  <img src="https://github.com/Anmol-Baranwal/Cool-GIFs-For-GitHub/assets/74038190/3fb2cdf6-8920-462e-87a4-95af376418aa" width="65" alt="Windows Terminal" />
  &nbsp;&nbsp;
  <img src="https://user-images.githubusercontent.com/74038190/212257465-7ce8d493-cac5-494e-982a-5a9deb852c4b.gif" width="65" alt="VS Code" />
</p>

```text
Core Language         Python 3.10+ (Standard Library Only)
Data Persistence      CSV Relational Storage (csv.DictReader / csv.writer)
Trading Engine        Validate-First Order Execution, Weighted Avg Cost Basis
Quantitative Logic    5-Day vs. 10-Day SMA Crossover, Volatility, 40% Risk Rule
CLI & Reporting       Interactive Console Menu, TXT Account Summary Export
Testing & CI          Unittest (9/9 Isolated Tests), GitHub Actions (Py 3.10–3.12)
```

---

## Quickstart & Testing

### Prerequisites
- **Python 3.10+** (no `pip install` required)

### Run the Simulator
```bash
git clone https://github.com/ishangupta1412/stock-market-simulator.git
cd stock-market-simulator

# Optional: reset sample market (8 stocks, 15 days, 'demo' user with Rs 100,000)
python setup_data.py

# Launch the interactive CLI (or double-click start.bat on Windows)
python main.py
```

### Run Automated Tests
```bash
python test_project.py
```
Expected output: `Ran 9 tests ... OK` (covers order validation, weighted holdings, full liquidation, daily simulation, SMA signals, 40% risk warnings, and report generation).

---

## Team & Academic Context

Developed for **Computational Thinking and Programming (`2026CSAE100`)**, Batch 43, Bennett University (Academic Year 2026–27):

| Member | Enrollment | Ownership |
| --- | --- | --- |
| **Ishan Gupta** | `S26CSEU1496` | Team Leader, CLI Interface (`main.py`), Testing (`test_project.py`) |
| **Aditya Kumar Gour** | `S26CSEU1510` | Data Persistence & Simulation (`data_handler.py`, `setup_data.py`) |
| **Aryan Srivastava** | `S26CSEU1503` | Trading Engine & Portfolio Accounting (`trading.py`) |
| **Ojas Tomar** | `S26CSEU1500` | Quantitative Analysis, Risk Guardrails & Reports (`analysis.py`) |
| **Rohan Singh Rathore** | `S26CSEU1501` | Documentation, Presentation & Live Demo |
