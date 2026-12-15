import tkinter as tk
from tkinter import messagebox

import icons
import variant as V
from compound_shapes import CubeShape, LineOOShape
from my_editor import MyEditor
from shapes import EllipseShape, LineShape, PointShape, RectShape
from tooltip import Tooltip

APP_NAME = "Lab4"
SHAPES = [PointShape, LineShape, RectShape, EllipseShape, LineOOShape, CubeShape]


editor = MyEditor()


class App:
    def __init__(self, root):
        self.root = root
        root.geometry("800x600")
        root.title(APP_NAME)

        self.type_var = tk.IntVar(value=0)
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

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Про програму", command=self.show_about)
        menubar.add_cascade(label="Довідка", menu=help_menu)

        self.root.config(menu=menubar)

    def select_type(self):
        editor.start(SHAPES[self.type_var.get()])

    def on_press(self, event):
        if not editor.on_press(event.x, event.y):
            self.on_array_full()
            return
        self.repaint()

    def on_motion(self, event):
        editor.on_motion(event.x, event.y)
        self.repaint()

    def on_release(self, event):
        editor.on_release(event.x, event.y)
        self.repaint()

    def repaint(self):
        editor.paint(self.canvas)

    def on_array_full(self):
        messagebox.showwarning(
            APP_NAME,
            f"Масив заповнено: максимум {V.ARRAY_SIZE} об'єктів.",
            parent=self.root,
    )

    def show_about(self):
        messagebox.showinfo(
            "Про програму",
            f"{APP_NAME} - графічний редактор об'єктів\nГрупа ІМ-51, Ж = {V.ZH}",
            parent=self.root,
    )


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
