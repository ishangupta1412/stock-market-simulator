# Contributing to Stock Market Simulator

Thank you for your interest in improving **Stock Market Simulator**.

## Architecture Rules

To keep the codebase clean, testable, and dependency-free:

1. **Zero External Dependencies**: Use only the Python standard library (`csv`, `os`, `random`, `datetime`, `unittest`, `tempfile`).
2. **Strict Layering**:
   - `main.py` handles CLI rendering and input validation only—no file I/O or financial math.
   - `data_handler.py` is the single module allowed to read or write files under `data/`.
   - `trading.py` and `analysis.py` contain pure domain logic and return structured results.
3. **Validate-First Execution**: Verify stock existence, positive quantities, and balance/holding constraints before mutating any state.

## Local Development & Testing

```bash
# 1. Reset sample market data (8 stocks, 15 trading days, demo user)
python setup_data.py

# 2. Run the automated unit test suite (runs in isolated temp directories)
python test_project.py

# 3. Launch the interactive CLI
python main.py
```

Ensure all 9 unit tests pass before opening a pull request.
