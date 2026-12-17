import subprocess
import sys
import time
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tkinter import messagebox, ttk

from ipc import PORTS, RemoteError, request


class Session:
    def __init__(self):
        self.started = {}
        self.directory = Path(__file__).resolve().parent

    def ensure_worker(self, role):
        try:
            request(role, "ping")
            return
        except ConnectionRefusedError:
            pass

        script = self.directory / f"{role}.py"
        process = subprocess.Popen([sys.executable, str(script), "--hidden"])
        self.started[role] = process
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            try:
                request(role, "ping")
                return
            except ConnectionRefusedError:
                if process.poll() is not None:
                    break
                time.sleep(0.05)
        raise RuntimeError(f"Не вдалося запустити {role}.")

    def run(self, n, minimum, maximum, placements):
        self.ensure_worker("Object2")
        copied = request(
            "Object2",
            "generate",
            n=n,
            minimum=minimum,
            maximum=maximum,
            geometry=placements[0],
        )
        self.ensure_worker("Object3")
        request(
            "Object3",
            "calculate",
            n=n,
            digest=copied["digest"],
            geometry=placements[1],
        )

    def stop(self):
        for role in PORTS:
            try:
                request(role, "stop")
            except (OSError, ValueError, RemoteError):
                pass
            process = self.started.get(role)
            if process is not None:
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


class ManagerWindow:
    def __init__(self, root):
        self.root = root
        self.session = Session()
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.job = None
        self.closing = False

        root.title("Lab6 — Менеджер")
        root.geometry("475x144+24+48")
        root.minsize(360, 144)
        root.protocol("WM_DELETE_WINDOW", self.close)

        menu = tk.Menu(root)
        session_menu = tk.Menu(menu, tearoff=False)
        session_menu.add_command(label="Виконати…", command=self.open_dialog)
        session_menu.add_separator()
        session_menu.add_command(label="Вихід", command=self.close)
        menu.add_cascade(label="Сеанс", menu=session_menu)
        root.configure(menu=menu)

        panel = ttk.Frame(root, padding=16)
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text="Визначник матриці").pack(anchor="w")
        self.status = tk.StringVar(value="Варіант 1")
        ttk.Label(panel, textvariable=self.status, wraplength=410).pack(
            anchor="w", pady=(6, 10)
        )
        self.button = ttk.Button(panel, text="Новий сеанс…", command=self.open_dialog)
        self.button.pack(anchor="w")

    def open_dialog(self):
        if self.job is not None or self.closing:
            return
        dialog = tk.Toplevel(self.root)
        dialog.title("Параметри")
        dialog.transient(self.root)
        dialog.resizable(False, False)
        dialog.grab_set()

        fields = ttk.Frame(dialog, padding=16)
        fields.pack()
        entries = []
        parameters = (("n (1–40)", "3"), ("Min", "-5"), ("Max", "5"))
        for row, (label, default) in enumerate(parameters):
            ttk.Label(fields, text=label).grid(row=row, column=0, sticky="w", pady=4)
            entry = ttk.Entry(fields, width=16)
            entry.insert(0, default)
            entry.grid(row=row, column=1, padx=(16, 0), pady=4)
            entries.append(entry)

        def submit(event=None):
            try:
                n, minimum, maximum = (int(entry.get()) for entry in entries)
                if not 1 <= n <= 40 or not -(2**31) <= minimum <= maximum < 2**31:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Некоректні параметри",
                    "Введіть цілі числа. n від 1 до 40, Min ≤ Max,\n"
                    "межі від −2147483648 до 2147483647.",
                    parent=dialog,
                )
                return

            dialog.destroy()
            self.button.state(["disabled"])
            self.status.set("Обробка матриці…")
            placements = self.worker_placements()
            self.job = self.executor.submit(
                self.session.run, n, minimum, maximum, placements
            )
            self.root.after(30, self.check_result)

        ttk.Button(fields, text="Виконати", command=submit).grid(
            row=3, column=0, columnspan=2, sticky="e", pady=(10, 0)
        )
        dialog.bind("<Return>", submit)
        dialog.bind("<Escape>", lambda event: dialog.destroy())
        entries[0].focus_set()
        entries[0].select_range(0, "end")

    def worker_placements(self):
        width = min(475, (self.root.winfo_screenwidth() - 64) // 2)
        height = min(330, self.root.winfo_screenheight() - 306)
        self.root.geometry(f"{width}x144+24+48")
        return (f"{width}x{height}+24+268", f"{width}x{height}+{width + 40}+268")

    def check_result(self):
        if self.job is None:
            return
        if not self.job.done():
            self.root.after(30, self.check_result)
            return
        try:
            self.job.result()
        except (OSError, KeyError, RuntimeError, ValueError, RemoteError) as error:
            self.status.set(f"Помилка сеансу: {error}")
        else:
            self.status.set("Готово. Матриця в Object2, визначник в Object3.")
        self.job = None
        self.button.state(["!disabled"])

    def close(self):
        if self.closing:
            return
        self.closing = True
        self.button.state(["disabled"])
        shutdown = self.executor.submit(self.session.stop)

        def finish():
            if shutdown.done():
                self.executor.shutdown()
                self.root.destroy()
            else:
                self.root.after(30, finish)

        finish()


def main():
    root = tk.Tk()
    ManagerWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
