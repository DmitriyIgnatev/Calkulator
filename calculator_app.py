import ast
import math
import tkinter as tk
from tkinter import ttk


class SafeCalculator:
    ALLOWED_BINARY = {
        ast.Add: lambda a, b: a + b,
        ast.Sub: lambda a, b: a - b,
        ast.Mult: lambda a, b: a * b,
        ast.Div: lambda a, b: a / b,
    }
    ALLOWED_UNARY = {
        ast.UAdd: lambda a: +a,
        ast.USub: lambda a: -a,
    }

    def evaluate(self, expression: str) -> float:
        normalized = expression.replace(" ", "").replace(",", ".")
        if not normalized:
            raise ValueError("Enter an expression.")
        tree = ast.parse(normalized, mode="eval")
        return float(self._eval_node(tree.body))

    def _eval_node(self, node: ast.AST) -> float:
        if isinstance(node, ast.Num):
            return float(node.n)

        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)

        if isinstance(node, ast.BinOp) and type(node.op) in self.ALLOWED_BINARY:
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            return self.ALLOWED_BINARY[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and type(node.op) in self.ALLOWED_UNARY:
            operand = self._eval_node(node.operand)
            return self.ALLOWED_UNARY[type(node.op)](operand)

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id != "sin":
                raise ValueError("Only sin(x) is supported.")
            if len(node.args) != 1:
                raise ValueError("sin expects one argument.")
            return math.sin(self._eval_node(node.args[0]))

        raise ValueError("Unsupported expression")


class CalculatorApp(tk.Tk):
    BUTTONS = [
        ["7", "8", "9", "/", "Clear"],
        ["4", "5", "6", "*", "("],
        ["1", "2", "3", "-", ")"],
        ["0", ".", "sin(", "+", "Back"],
    ]

    def __init__(self):
        super().__init__()
        self.title("Calculator")
        self.geometry("520x420")
        self.minsize(520, 420)

        self.calculator = SafeCalculator()
        self.expression_var = tk.StringVar()
        self.result_var = tk.StringVar(value="Result will appear here.")

        container = ttk.Frame(self, padding=16)
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)

        ttk.Label(container, text="Calculator", font=("Segoe UI", 16, "bold")).grid(
            row=0, column=0, sticky="w"
        )
        self.entry = ttk.Entry(container, textvariable=self.expression_var, font=("Consolas", 15))
        self.entry.grid(
            row=1, column=0, sticky="ew", pady=(12, 12)
        )

        keypad = ttk.Frame(container)
        keypad.grid(row=2, column=0, sticky="ew")
        for column in range(5):
            keypad.columnconfigure(column, weight=1)

        for row_index, row_values in enumerate(self.BUTTONS):
            for column_index, value in enumerate(row_values):
                ttk.Button(
                    keypad,
                    text=value,
                    command=lambda current=value: self.handle_button(current),
                ).grid(
                    row=row_index,
                    column=column_index,
                    sticky="nsew",
                    padx=4,
                    pady=4,
                    ipady=8,
                )

        ttk.Button(container, text="=", command=self.calculate).grid(
            row=3, column=0, sticky="ew", pady=(8, 0)
        )
        ttk.Label(container, textvariable=self.result_var, font=("Segoe UI", 12)).grid(
            row=4, column=0, sticky="w", pady=(12, 0)
        )

        self.entry.bind("<Return>", lambda event: self.calculate())

    def append_to_expression(self, value: str) -> None:
        self.expression_var.set(self.expression_var.get() + value)

    def backspace(self) -> None:
        self.expression_var.set(self.expression_var.get()[:-1])

    def clear(self) -> None:
        self.expression_var.set("")
        self.result_var.set("Result will appear here.")

    def handle_button(self, value: str) -> None:
        if value == "Clear":
            self.clear()
            return
        if value == "Back":
            self.backspace()
            return
        self.append_to_expression(value)

    def calculate(self) -> None:
        try:
            result = self.calculator.evaluate(self.expression_var.get())
            self.result_var.set(f"Result: {result:.10g}")
        except ZeroDivisionError:
            self.result_var.set("Error: division by zero.")
        except (SyntaxError, ValueError):
            self.result_var.set("Error: invalid expression.")
        except Exception:
            self.result_var.set("Error while calculating.")


if __name__ == "__main__":
    app = CalculatorApp()
    app.mainloop()
