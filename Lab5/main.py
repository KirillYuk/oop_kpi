import tkinter as tk
from tkinter import filedialog, messagebox

import icons
import variant as V
from compound_shapes import CubeShape, LineOOShape
from my_editor import MyEditor
from my_table import MyTable
from shapes import EllipseShape, LineShape, PointShape, RectShape
from tooltip import Tooltip

APP_NAME = "Lab5"
SHAPES = [PointShape, LineShape, RectShape, EllipseShape, LineOOShape, CubeShape]
CLASSES = {shape_class.NAME: shape_class for shape_class in SHAPES}
FILE_TYPES = [("Текстові файли", "*.txt")]


class App:
    def __init__(self, root):
        self.root = root
        root.geometry("800x600")
        root.title(APP_NAME)

        self.editor = MyEditor.instance()
        self.table = None
        self.type_var = tk.IntVar(
            value=0
        )
        self.table_var = tk.BooleanVar(value=False)
        self.icons = []

        self.create_toolbar()
        self.canvas = tk.Canvas(root, bg="white", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_motion)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.create_menu()

    def create_toolbar(self):
        toolbar = tk.Frame(self.root, relief="raised", borderwidth=1)
        toolbar.pack(side="top", fill="x")
        for index, shape_class in enumerate(SHAPES):
            icon = icons.make_icon(shape_class.ICON)
            self.icons.append(icon)
            button = tk.Radiobutton(
                toolbar,
                image=icon,
                indicatoron=False,
                variable=self.type_var,
                value=index,
                command=self.select_type,
            )
            button.pack(side="left", padx=2, pady=2)
            Tooltip(button, shape_class.NAME)

    def create_menu(self):
        menubar = tk.Menu(self.root, tearoff=0)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Відкрити...", command=self.open_file)
        file_menu.add_command(label="Зберегти як...", command=self.save_file)
        file_menu.add_separator()
        file_menu.add_command(label="Вихід", command=self.root.destroy)
        menubar.add_cascade(label="Файл", menu=file_menu)

        objects_menu = tk.Menu(menubar, tearoff=0)
        for index, shape_class in enumerate(SHAPES):
            objects_menu.add_radiobutton(
                label=shape_class.NAME,
                variable=self.type_var,
                value=index,
                command=self.select_type,
            )
        menubar.add_cascade(label="Об'єкти", menu=objects_menu)

        window_menu = tk.Menu(menubar, tearoff=0)
        window_menu.add_checkbutton(
            label="Таблиця об'єктів", variable=self.table_var, command=self.toggle_table
        )
        menubar.add_cascade(label="Вікно", menu=window_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Про програму", command=self.show_about)
        menubar.add_cascade(label="Довідка", menu=help_menu)

        self.root.config(menu=menubar)

    def select_type(self):
        self.editor.start(SHAPES[self.type_var.get()])

    def on_press(self, event):
        if not self.editor.on_press(event.x, event.y):
            self.on_array_full()
            return
        self.repaint()

    def on_motion(self, event):
        self.editor.on_motion(event.x, event.y)
        self.repaint()

    def on_release(self, event):
        self.editor.on_release(event.x, event.y)
        self.refresh_table()
        self.repaint()

    def repaint(self):
        self.editor.paint(self.canvas)

    def toggle_table(self):
        if self.table_var.get():
            self.table = MyTable(
                self.root, self.on_table_select, self.on_table_delete, self.close_table
            )
            self.refresh_table()
        else:
            self.close_table()

    def close_table(self):
        if self.table is not None:
            self.table.close()
            self.table = None
            self.editor.select(None)
            self.repaint()
        self.table_var.set(False)

    def refresh_table(self):
        if self.table is not None:
            self.table.fill(self.editor.rows())

    def on_table_select(self, index):
        self.editor.select(index)
        self.repaint()

    def on_table_delete(self, index):
        self.editor.delete(index)
        self.refresh_table()
        self.repaint()

    def save_file(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt", filetypes=FILE_TYPES
        )
        if not path:
            return
        try:
            self.editor.save(path)
        except OSError as error:
            messagebox.showerror(APP_NAME, f"Не вдалося записати файл:\n{error}")

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=FILE_TYPES)
        if not path:
            return
        try:
            self.editor.load(path, CLASSES)
        except (OSError, ValueError) as error:
            messagebox.showerror(APP_NAME, f"Не вдалося відкрити файл:\n{error}")
            return
        self.refresh_table()
        self.repaint()

    def on_array_full(self):
        messagebox.showwarning(
            APP_NAME, f"Масив заповнено: максимум {V.ARRAY_SIZE} об'єктів."
        )

    def show_about(self):
        messagebox.showinfo(
            "Про програму",
            f"{APP_NAME} - графічний редактор об'єктів\nГрупа ІМ-51, Ж = {V.ZH}",
        )


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
