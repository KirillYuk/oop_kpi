import tkinter as tk
from tkinter import ttk


class MyTable:
    COLUMNS = ("№", "Тип", "x1", "y1", "x2", "y2")

    def __init__(self, parent, on_select, on_delete, on_close):
        self.on_select = on_select
        self.on_delete = on_delete
        self.window = tk.Toplevel(parent)
        self.window.title("Таблиця об'єктів")
        self.window.geometry("440x300")
        self.window.transient(parent)
        self.window.protocol("WM_DELETE_WINDOW", on_close)

        self.tree = ttk.Treeview(
            self.window, columns=self.COLUMNS, show="headings", selectmode="browse"
        )
        for name in self.COLUMNS:
            self.tree.heading(name, text=name)
            self.tree.column(name, width=150 if name == "Тип" else 50, anchor="center")
        scrollbar = ttk.Scrollbar(self.window, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        bottom = tk.Frame(self.window)
        bottom.pack(side="bottom", pady=4)
        tk.Button(bottom, text="Видалити виділений", command=self.delete_selected).pack(
            side="left", padx=6
        )
        self.select_last = tk.BooleanVar(value=False)
        tk.Checkbutton(
            bottom, text="Виділяти останній", variable=self.select_last
        ).pack(side="left", padx=6)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

        self.tree.bind("<<TreeviewSelect>>", self.selected)
        self.tree.bind("<Delete>", lambda event: self.delete_selected())

    def fill(self, rows):
        self.tree.delete(*self.tree.get_children())
        for number, row in enumerate(rows, 1):
            self.tree.insert("", "end", values=(number, *row))
        if rows:
            last = self.tree.get_children()[-1]
            if self.select_last.get():
                self.tree.selection_set(last)
            self.tree.see(last)

    def close(self):
        self.window.destroy()

    def selected(self, event):
        chosen = self.tree.selection()
        self.on_select(self.tree.index(chosen[0]) if chosen else None)

    def delete_selected(self):
        chosen = self.tree.selection()
        if chosen:
            self.on_delete(self.tree.index(chosen[0]))
