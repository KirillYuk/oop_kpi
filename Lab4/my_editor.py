import variant as V
from shapes import PointShape


class MyEditor:
    def __init__(self):
        self.shape_class = PointShape
        self.current = None
        self.pcshape = []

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

    def paint(self, canvas):
        canvas.delete("all")
        for shape in self.pcshape:
            shape.draw(canvas)
        if self.current is not None:
            self.current.draw(canvas, rubber=True)
