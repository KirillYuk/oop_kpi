from abc import ABC, abstractmethod

import icons
import variant as V


class Shape(ABC):
    NAME = ""
    ICON = None
    COLOR = "black"

    def __init__(self, x, y):
        self.x1 = self.x2 = x
        self.y1 = self.y2 = y

    def set_end(self, x, y):
        self.x2, self.y2 = x, y

    @abstractmethod
    def draw(self, canvas, rubber=False):
        pass

    def _color(self, rubber):
        return V.RUBBER_COLOR if rubber else self.COLOR

    @staticmethod
    def _dash(rubber):
        return V.RUBBER_DASH if rubber else None

    def _draw_part(self, part_class, canvas, rubber, x1, y1, x2, y2):
        saved = (self.x1, self.y1, self.x2, self.y2)
        self.x1, self.y1, self.x2, self.y2 = x1, y1, x2, y2
        part_class.draw(self, canvas, rubber)
        self.x1, self.y1, self.x2, self.y2 = saved


class PointShape(Shape):
    NAME = "Крапка"
    ICON = icons.POINT

    def draw(self, canvas, rubber=False):
        color = self._color(rubber)
        canvas.create_oval(
            self.x2 - 2,
            self.y2 - 2,
            self.x2 + 2,
            self.y2 + 2,
            fill=color,
            outline=color,
        )


class LineShape(Shape):
    NAME = "Лінія"
    ICON = icons.LINE

    def draw(self, canvas, rubber=False):
        canvas.create_line(
            self.x1,
            self.y1,
            self.x2,
            self.y2,
            fill=self._color(rubber),
            dash=self._dash(rubber),
        )


class RectShape(Shape):
    NAME = "Прямокутник"
    ICON = icons.RECT
    FILL = V.RECT_FILL

    def draw(self, canvas, rubber=False):
        canvas.create_rectangle(
            self.x1,
            self.y1,
            self.x2,
            self.y2,
            outline=self._color(rubber),
            dash=self._dash(rubber),
            fill="" if rubber else self.FILL,
        )


class EllipseShape(Shape):
    NAME = "Еліпс"
    ICON = icons.ELLIPSE

    def draw(self, canvas, rubber=False):
        canvas.create_oval(
            2 * self.x1 - self.x2,
            2 * self.y1 - self.y2,
            self.x2,
            self.y2,
            outline=self._color(rubber),
            dash=self._dash(rubber),
        )
