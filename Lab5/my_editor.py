import variant as V
from shapes import PointShape


class MyEditor:
    def __new__(cls):
        return cls.instance()

    @staticmethod
    def instance():
        if not hasattr(MyEditor.instance, "obj"):
            obj = object.__new__(MyEditor)
            obj.shape_class = PointShape
            obj.current = None
            obj.pcshape = []
            obj.selected = None
            MyEditor.instance.obj = obj

        return MyEditor.instance.obj

    def start(self, shape_class):
        self.shape_class = shape_class

    def on_press(self, x, y):
        if len(self.pcshape) >= V.ARRAY_SIZE:
            return False
        self.current = self.shape_class(x, y)
        return True

    def on_motion(self, x, y):
        if self.current is not None:
            self.current.set_end(x, y)

    def on_release(self, x, y):
        if self.current is not None:
            self.current.set_end(x, y)
            self.pcshape.append(self.current)
            self.current = None
            self.selected = None

    def select(self, index):
        self.selected = index

    def delete(self, index):
        del self.pcshape[index]
        self.selected = None

    def rows(self):
        return [(s.NAME, s.x1, s.y1, s.x2, s.y2) for s in self.pcshape]

    def save(self, path):
        with open(path, "w", encoding="utf-8") as file:
            for shape in self.pcshape:  # noqa: FURB122
                file.write(
                    f"{shape.NAME};{shape.x1};{shape.y1};{shape.x2};{shape.y2}\n"
                )

    def load(self, path, classes):
        shapes = []
        with open(path, encoding="utf-8") as file:
            for number, line in enumerate(file, 1):
                if not line.strip():
                    continue
                try:
                    name, x1, y1, x2, y2 = line.strip().split(";")
                    shape = classes[name](int(x1), int(y1))
                    shape.set_end(int(x2), int(y2))
                except (ValueError, KeyError):
                    raise ValueError(f"Рядок {number}: неправильний запис")
                shapes.append(shape)
        if len(shapes) > V.ARRAY_SIZE:
            raise ValueError(f"У файлі {len(shapes)} об'єктів, максимум {V.ARRAY_SIZE}")
        self.pcshape = shapes
        self.current = None
        self.selected = None

    def paint(self, canvas):
        canvas.delete("all")
        frame = None
        for index, shape in enumerate(self.pcshape):
            before = len(canvas.find_all())
            shape.draw(canvas)
            if index == self.selected:
                frame = canvas.bbox(*canvas.find_all()[before:])
        if frame is not None:
            canvas.create_rectangle(
                frame[0] - 4,
                frame[1] - 4,
                frame[2] + 4,
                frame[3] + 4,
                outline="red",
                width=2,
            )
        if self.current is not None:
            self.current.draw(canvas, rubber=True)
