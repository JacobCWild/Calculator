# Calculator

A Python calculator app using CustomTkinter. Includes:
- Standard calculator
- Scientific calculator
- Graphing calculator (uses matplotlib)
- Conversion calculator (length, temperature, mass)

Requirements:
- Python 3.8+
- See `requirements.txt`

Run:
```bash
pip install -r requirements.txt
python main.py
```

Usage:
- Standard & Scientific: enter expressions (supports functions like `sin`, `cos`, `log`, `sqrt`, `pow`, `pi`, `e`). Use `^` for power or `pow()`.
- Graphing: enter a function of `x` (e.g. `sin(x) + 0.5*x`), set range, click Plot.
- Conversion: choose category, units, and value, then click Convert.

Notes:
- Expressions are evaluated by a safe AST-based evaluator — only math functions and safe operators are allowed.
- For scientific functions, parentheses are added automatically for functions (e.g. press `sin` -> `sin(`).