import random
import tkinter as tk
from hashlib import sha256
from tkinter import ttk

from ipc import present, serve


class MatrixWindow:
    def __init__(self, root):
        self.root = root
        root.title("Object2 — Матриця")
        root.minsize(260, 160)
        self.summary = ttk.Label(root, text="Очікування параметрів від Lab6")
        self.summary.pack(anchor="w", padx=12, pady=(12, 8))

        table = ttk.Frame(root)
        table.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        table.columnconfigure(0, weight=1)
        table.rowconfigure(0, weight=1)
        self.values = tk.Text(
            table, wrap="none", font="TkFixedFont", state="disabled", padx=8, pady=8
        )
        vertical = ttk.Scrollbar(table, orient="vertical", command=self.values.yview)
        horizontal = ttk.Scrollbar(
            table, orient="horizontal", command=self.values.xview
        )
        self.values.configure(
            yscrollcommand=vertical.set, xscrollcommand=horizontal.set
        )
        self.values.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")

    def handle(self, message):
        if message["command"] != "generate":
            raise ValueError("Невідома команда для Object2.")
        n, minimum, maximum = message["n"], message["minimum"], message["maximum"]
        if any(type(value) is not int for value in (n, minimum, maximum)):
            raise ValueError("Параметри мають бути цілими числами.")
        if not 1 <= n <= 40 or not -(2**31) <= minimum <= maximum < 2**31:
            raise ValueError("Некоректний розмір матриці або діапазон.")
        matrix = [
            [random.randint(minimum, maximum) for _ in range(n)] for _ in range(n)
        ]
        data = "\n".join(" ".join(map(str, row)) for row in matrix)
        width = max(len(str(minimum)), len(str(maximum)))
        aligned = "\n".join(
            "  ".join(f"{value:>{width}}" for value in row) for row in matrix
        )

        self.root.clipboard_clear()
        self.root.clipboard_append(data)
        self.values.configure(state="normal")
        self.values.delete("1.0", "end")
        self.values.insert("1.0", aligned)
        self.values.configure(state="disabled")
        self.summary.configure(text=f"Матриця {n} × {n}   [{minimum}, {maximum}]")
        present(self.root, message["geometry"])
        return {"state": "copied", "digest": sha256(data.encode()).hexdigest()}


def main():
    root = tk.Tk()
    window = MatrixWindow(root)
    serve(root, "Object2", window.handle)


if __name__ == "__main__":
    main()
