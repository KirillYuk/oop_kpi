import tkinter as tk
from hashlib import sha256
from tkinter import ttk

from ipc import present, serve


def determinant(matrix):
    n = len(matrix)
    a = [row[:] for row in matrix]
    sign = previous = 1
    for k in range(n - 1):
        pivot_row = next((i for i in range(k, n) if a[i][k] != 0), None)
        if pivot_row is None:
            return 0
        if pivot_row != k:
            a[k], a[pivot_row] = a[pivot_row], a[k]
            sign = -sign

        pivot = a[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                a[i][j] = (a[i][j] * pivot - a[i][k] * a[k][j]) // previous
            a[i][k] = 0
        previous = pivot
    return sign * a[-1][-1]


class DeterminantWindow:
    def __init__(self, root):
        self.root = root
        root.title("Object3 — Визначник")
        root.minsize(260, 160)
        self.summary = ttk.Label(root, text="Очікування даних від Lab6")
        self.summary.pack(anchor="w", padx=12, pady=(12, 8))
        self.value = tk.Text(
            root,
            wrap="char",
            font=("TkFixedFont", 16),
            state="disabled",
            padx=8,
            pady=8,
        )
        self.value.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def handle(self, message):
        if message["command"] != "calculate":
            raise ValueError("Невідома команда для Object3.")
        try:
            data = self.root.clipboard_get()
        except tk.TclError as error:
            raise ValueError("У буфері обміну немає текстової матриці.") from error
        if sha256(data.encode()).hexdigest() != message["digest"]:
            raise ValueError("Вміст буфера обміну змінився під час сеансу.")
        n = message["n"]
        matrix = [list(map(int, row.split())) for row in data.splitlines()]
        if len(matrix) != n or any(len(row) != n for row in matrix):
            raise ValueError("Розмір матриці в буфері не збігається з параметром n.")

        value = determinant(matrix)
        self.summary.configure(text=f"Визначник матриці {n} × {n}")
        self.value.configure(state="normal")
        self.value.delete("1.0", "end")
        self.value.insert("1.0", f"det(A) = {value}")
        self.value.configure(state="disabled")
        present(self.root, message["geometry"])
        return {"state": "calculated"}


def main():
    root = tk.Tk()
    window = DeterminantWindow(root)
    serve(root, "Object3", window.handle)


if __name__ == "__main__":
    main()
