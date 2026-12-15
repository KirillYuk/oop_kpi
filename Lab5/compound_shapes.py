import icons
from shapes import EllipseShape, LineShape, RectShape

CIRCLE_RADIUS = 6


def _corners(rect):
    x1, y1, x2, y2 = rect
    return [(x1, y1), (x2, y1), (x1, y2), (x2, y2)]


class LineOOShape(LineShape, EllipseShape):
    NAME = "Лінія з кружечками"
    ICON = icons.LINE_OO
    COLOR = "green"

    def draw(self, canvas, rubber=False):
        LineShape.draw(self, canvas, rubber)
        for x, y in ((self.x1, self.y1), (self.x2, self.y2)):
            self._draw_part(
                EllipseShape, canvas, rubber, x, y, x + CIRCLE_RADIUS, y + CIRCLE_RADIUS
            )


class CubeShape(LineShape, RectShape):
    NAME = "Каркас куба"
    ICON = icons.CUBE
    COLOR = "purple"
    FILL = ""

    def draw(self, canvas, rubber=False):
        left, right = sorted((self.x1, self.x2))
        top, bottom = sorted((self.y1, self.y2))
        shift = min(right - left, bottom - top) // 3
        front = (left, top + shift, right - shift, bottom)
        back = (left + shift, top, right, bottom - shift)
        self._draw_part(RectShape, canvas, rubber, *front)
        self._draw_part(RectShape, canvas, rubber, *back)
        for (fx, fy), (bx, by) in zip(_corners(front), _corners(back)):
            self._draw_part(LineShape, canvas, rubber, fx, fy, bx, by)
