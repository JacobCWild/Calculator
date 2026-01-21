"""
Calculator app using customtkinter with:
- Standard calculator
- Scientific calculator
- Graphing calculator (matplotlib)
- Conversion calculator (length, mass, temperature)

Run:
    pip install -r requirements.txt
    python main.py
"""
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import math
import ast
import operator as op
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

ctk.set_appearance_mode("system")
ctk.set_default_color_theme("dark-blue")

SAFE_NAMES = {
    k: getattr(math, k) for k in (
        'sin', 'cos', 'tan', 'asin', 'acos', 'atan',
        'sinh', 'cosh', 'tanh',
        'log', 'log10', 'sqrt', 'exp', 'floor', 'ceil', 'fabs'
    ) if hasattr(math, k)
}
SAFE_NAMES.update({
    'pi': math.pi,
    'e': math.e,
    'abs': abs,
    'pow': pow
})

# allowed operators mapping for AST eval
ALLOWED_OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
    ast.Mod: op.mod,
    ast.FloorDiv: op.floordiv,
}


class SafeEval(ast.NodeVisitor):
    def __init__(self, names=None):
        self.names = dict(SAFE_NAMES)
        if names:
            self.names.update(names)

    def visit(self, node):
        if isinstance(node, ast.Expression):
            return self.visit(node.body)
        return super().visit(node)

    def visit_BinOp(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        op_type = type(node.op)
        if op_type in ALLOWED_OPERATORS:
            return ALLOWED_OPERATORS[op_type](left, right)
        raise ValueError(f"Operator {op_type} not allowed")

    def visit_UnaryOp(self, node):
        operand = self.visit(node.operand)
        op_type = type(node.op)
        if op_type in ALLOWED_OPERATORS:
            return ALLOWED_OPERATORS[op_type](operand)
        raise ValueError(f"Unary operator {op_type} not allowed")

    def visit_Num(self, node):
        return node.n

    def visit_Constant(self, node):
        # Python 3.8+: constants
        return node.value

    def visit_Name(self, node):
        if node.id in self.names:
            return self.names[node.id]
        raise NameError(f"Use of name '{node.id}' is not allowed")

    def visit_Call(self, node):
        func = node.func
        if isinstance(func, ast.Name):
            fname = func.id
            if fname in self.names and callable(self.names[fname]):
                args = [self.visit(a) for a in node.args]
                return self.names[fname](*args)
        raise ValueError("Function calls not allowed or unknown function")

    def generic_visit(self, node):
        raise ValueError(f"Unsupported expression: {type(node).__name__}")


def safe_eval(expr, names=None):
    # normalize ^ -> ** and ln -> log
    expr = expr.replace('^', '**')
    expr = expr.replace('ln(', 'log(')
    tree = ast.parse(expr, mode='eval')
    return SafeEval(names).visit(tree)


class CalculatorApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Calculator")
        self.geometry("900x620")
        self.minsize(800, 600)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.tabview = ctk.CTkTabview(self, width=900)
        self.tabview.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        self.tabview.add("Standard")
        self.tabview.add("Scientific")
        self.tabview.add("Graphing")
        self.tabview.add("Conversion")

        self._build_standard_tab()
        self._build_scientific_tab()
        self._build_graphing_tab()
        self._build_conversion_tab()

    # -------------------------
    # Standard Calculator Tab
    # -------------------------
    def _build_standard_tab(self):
        frame = self.tabview.tab("Standard")
        frame.grid_rowconfigure(0, weight=0)
        frame.grid_rowconfigure(1, weight=1)

        top = ctk.CTkFrame(frame)
        top.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        top.grid_columnconfigure(0, weight=1)

        self.std_display = ctk.CTkEntry(top, font=("Helvetica", 24), justify="right")
        self.std_display.grid(row=0, column=0, padx=6, pady=6, sticky="ew")

        btn_frame = ctk.CTkFrame(frame)
        btn_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        for r in range(5):
            btn_frame.grid_rowconfigure(r, weight=1)
        for c in range(4):
            btn_frame.grid_columnconfigure(c, weight=1)

        buttons = [
            ('7', '8', '9', '/'),
            ('4', '5', '6', '*'),
            ('1', '2', '3', '-'),
            ('0', '.', '=', '+'),
            ('C', '⌫', '(', ')'),
        ]

        for r, row in enumerate(buttons):
            for c, ch in enumerate(row):
                action = (lambda x=ch: self._std_on_button(x))
                btn = ctk.CTkButton(btn_frame, text=ch, command=action, font=("Helvetica", 18))
                btn.grid(row=r, column=c, padx=4, pady=4, sticky="nsew")

    def _std_on_button(self, ch):
        if ch == 'C':
            self.std_display.delete(0, tk.END)
        elif ch == '⌫':
            current = self.std_display.get()
            self.std_display.delete(0, tk.END)
            self.std_display.insert(0, current[:-1])
        elif ch == '=':
            expr = self.std_display.get()
            try:
                result = safe_eval(expr)
                self.std_display.delete(0, tk.END)
                self.std_display.insert(0, str(result))
            except Exception as e:
                messagebox.showerror("Error", f"Invalid expression: {e}")
        else:
            self.std_display.insert(tk.END, ch)

    # -------------------------
    # Scientific Calculator Tab
    # -------------------------
    def _build_scientific_tab(self):
        frame = self.tabview.tab("Scientific")
        frame.grid_rowconfigure(0, weight=0)
        frame.grid_rowconfigure(1, weight=1)

        top = ctk.CTkFrame(frame)
        top.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        top.grid_columnconfigure(0, weight=1)

        self.sci_display = ctk.CTkEntry(top, font=("Helvetica", 20), justify="right")
        self.sci_display.grid(row=0, column=0, padx=6, pady=6, sticky="ew")

        btn_frame = ctk.CTkFrame(frame)
        btn_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

        for r in range(6):
            btn_frame.grid_rowconfigure(r, weight=1)
        for c in range(6):
            btn_frame.grid_columnconfigure(c, weight=1)

        sci_buttons = [
            ('sin', 'cos', 'tan', 'log', 'ln', 'sqrt'),
            ('asin', 'acos', 'atan', 'exp', 'pi', 'e'),
            ('7', '8', '9', '/', '(', ')'),
            ('4', '5', '6', '*', '^', '%'),
            ('1', '2', '3', '-', 'abs', 'pow'),
            ('0', '.', '=', '+', 'C', '⌫')
        ]

        for r, row in enumerate(sci_buttons):
            for c, ch in enumerate(row):
                action = (lambda x=ch: self._sci_on_button(x))
                btn = ctk.CTkButton(btn_frame, text=ch, command=action, font=("Helvetica", 14))
                btn.grid(row=r, column=c, padx=4, pady=4, sticky="nsew")

    def _sci_on_button(self, ch):
        if ch == 'C':
            self.sci_display.delete(0, tk.END)
        elif ch == '⌫':
            curr = self.sci_display.get()
            self.sci_display.delete(0, tk.END)
            self.sci_display.insert(0, curr[:-1])
        elif ch == '=':
            expr = self.sci_display.get()
            try:
                result = safe_eval(expr)
                self.sci_display.delete(0, tk.END)
                self.sci_display.insert(0, str(result))
            except Exception as e:
                messagebox.showerror("Error", f"Invalid expression: {e}")
        elif ch in ('pi', 'e'):
            self.sci_display.insert(tk.END, ch)
        elif ch in ('ln',):
            self.sci_display.insert(tk.END, 'ln(')
        elif ch in ('pow',):
            self.sci_display.insert(tk.END, 'pow(')
        else:
            # for functions add parentheses
            if ch.isalpha() and ch not in ('abs',):
                self.sci_display.insert(tk.END, f"{ch}(")
            else:
                self.sci_display.insert(tk.END, ch)

    # -------------------------
    # Graphing Calculator Tab
    # -------------------------
    def _build_graphing_tab(self):
        frame = self.tabview.tab("Graphing")
        control = ctk.CTkFrame(frame)
        control.pack(side="top", fill="x", padx=10, pady=8)

        tk.Label(control, text="f(x) = ", font=("Helvetica", 14)).pack(side="left", padx=(6, 0))
        self.func_entry = ctk.CTkEntry(control, width=300, placeholder_text="e.g. sin(x) + 0.5*x")
        self.func_entry.pack(side="left", padx=6)

        tk.Label(control, text="from", font=("Helvetica", 12)).pack(side="left", padx=(10, 0))
        self.from_entry = ctk.CTkEntry(control, width=80)
        self.from_entry.pack(side="left", padx=6)
        self.from_entry.insert(0, "-10")

        tk.Label(control, text="to", font=("Helvetica", 12)).pack(side="left", padx=(6, 0))
        self.to_entry = ctk.CTkEntry(control, width=80)
        self.to_entry.pack(side="left", padx=6)
        self.to_entry.insert(0, "10")

        plot_btn = ctk.CTkButton(control, text="Plot", command=self._plot_function)
        plot_btn.pack(side="left", padx=8)

        # plotting area
        plot_frame = ctk.CTkFrame(frame)
        plot_frame.pack(side="top", fill="both", expand=True, padx=10, pady=8)

        self.figure = Figure(figsize=(5, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def _plot_function(self):
        expr = self.func_entry.get().strip()
        if not expr:
            messagebox.showwarning("Input required", "Please enter a function of x to plot.")
            return
        try:
            x0 = float(self.from_entry.get())
            x1 = float(self.to_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid range values. Use numeric values.")
            return
        if x1 <= x0:
            messagebox.showerror("Error", "End value must be greater than start value.")
            return

        xs = np.linspace(x0, x1, 500)
        ys = []
        for x in xs:
            try:
                val = safe_eval(expr, names={'x': float(x)})
            except Exception:
                val = np.nan
            ys.append(val)

        self.ax.clear()
        self.ax.plot(xs, ys, label=f"f(x)={expr}")
        self.ax.grid(True)
        self.ax.legend()
        self.canvas.draw()

    # -------------------------
    # Conversion Calculator Tab
    # -------------------------
    def _build_conversion_tab(self):
        frame = self.tabview.tab("Conversion")
        left = ctk.CTkFrame(frame, width=400)
        left.pack(side="left", fill="y", padx=10, pady=8)

        right = ctk.CTkFrame(frame)
        right.pack(side="left", fill="both", expand=True, padx=10, pady=8)

        # categories
        tk.Label(left, text="Category", font=("Helvetica", 12)).pack(pady=(6, 4))
        self.category_var = tk.StringVar(value="Length")
        categories = ["Length", "Temperature", "Mass"]
        self.cat_menu = ctk.CTkOptionMenu(left, values=categories, command=self._on_category_change)
        self.cat_menu.set("Length")
        self.cat_menu.pack(fill="x", padx=6, pady=6)

        tk.Label(left, text="From", font=("Helvetica", 12)).pack(pady=(10, 4))
        self.from_unit = tk.StringVar()
        self.from_menu = ctk.CTkOptionMenu(left, values=[], variable=self.from_unit)
        self.from_menu.pack(fill="x", padx=6, pady=6)

        tk.Label(left, text="To", font=("Helvetica", 12)).pack(pady=(10, 4))
        self.to_unit = tk.StringVar()
        self.to_menu = ctk.CTkOptionMenu(left, values=[], variable=self.to_unit)
        self.to_menu.pack(fill="x", padx=6, pady=6)

        tk.Label(left, text="Value", font=("Helvetica", 12)).pack(pady=(10, 4))
        self.conv_entry = ctk.CTkEntry(left)
        self.conv_entry.pack(fill="x", padx=6, pady=6)

        conv_btn = ctk.CTkButton(left, text="Convert", command=self._do_convert)
        conv_btn.pack(padx=6, pady=10, fill="x")

        tk.Label(right, text="Result", font=("Helvetica", 14)).pack(pady=(6, 4))
        self.result_label = tk.Label(right, text="", font=("Helvetica", 18), anchor="w", justify="left")
        self.result_label.pack(fill="both", padx=6, pady=6, expand=True)

        # initialize units
        self.units = {
            'Length': ['m', 'km', 'cm', 'mm', 'in', 'ft', 'yd', 'mi'],
            'Temperature': ['C', 'F', 'K'],
            'Mass': ['kg', 'g', 'lb', 'oz']
        }
        self._on_category_change("Length")

    def _on_category_change(self, value):
        vals = self.units.get(value, [])
        self.from_menu.configure(values=vals)
        self.to_menu.configure(values=vals)
        if vals:
            self.from_menu.set(vals[0])
            self.to_menu.set(vals[1] if len(vals) > 1 else vals[0])

    def _do_convert(self):
        category = self.cat_menu.get()
        frm = self.from_menu.get()
        to = self.to_menu.get()
        val = self.conv_entry.get()
        try:
            v = float(val)
        except ValueError:
            messagebox.showerror("Error", "Please enter a numeric value to convert.")
            return

        try:
            result = self._convert(category, frm, to, v)
            self.result_label.config(text=f"{v} {frm} = {result} {to}")
        except Exception as e:
            messagebox.showerror("Conversion error", str(e))

    def _convert(self, category, frm, to, value):
        if category == 'Length':
            # base unit meters
            conv = {
                'm': 1.0,
                'km': 1000.0,
                'cm': 0.01,
                'mm': 0.001,
                'in': 0.0254,
                'ft': 0.3048,
                'yd': 0.9144,
                'mi': 1609.344
            }
            meters = value * conv[frm]
            return round(meters / conv[to], 8)
        elif category == 'Mass':
            # base unit kg
            conv = {
                'kg': 1.0,
                'g': 0.001,
                'lb': 0.45359237,
                'oz': 0.028349523125
            }
            kg = value * conv[frm]
            return round(kg / conv[to], 8)
        elif category == 'Temperature':
            # convert to Celsius then to target
            def to_c(v, u):
                if u == 'C':
                    return v
                if u == 'F':
                    return (v - 32) * 5.0 / 9.0
                if u == 'K':
                    return v - 273.15
                raise ValueError
            def from_c(v, u):
                if u == 'C':
                    return v
                if u == 'F':
                    return v * 9.0 / 5.0 + 32
                if u == 'K':
                    return v + 273.15
                raise ValueError
            c = to_c(value, frm)
            return round(from_c(c, to), 6)
        else:
            raise ValueError("Unknown category")

if __name__ == "__main__":
    app = CalculatorApp()
    app.mainloop()