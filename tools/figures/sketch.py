"""A tiny pen for drawing book figures that look sketched by hand.

Every stroke is a slightly bowed cubic with jittered ends, drawn twice the way
a person goes back over a line. Corners overshoot. Nothing is perfectly
straight, centered, or symmetric unless the layout asks for it.
"""

import math
import random
from xml.sax.saxutils import escape

INK = "#27231e"
SOFT = "#6f665b"
RED = "#b4402a"
BLUE = "#2e5f8f"
HIGHLIGHT = "#f1cf6b"
PAPER = "#fbf7ee"

HAND = "'Segoe Print', 'Bradley Hand', 'Chalkboard SE', 'Comic Neue', 'Comic Sans MS', cursive"
MONO = "ui-monospace, 'Cascadia Mono', Menlo, Consolas, monospace"
SERIF = "Georgia, 'Iowan Old Style', 'Palatino Linotype', serif"


def _f(value):
    text = f"{value:.1f}"
    return text[:-2] if text.endswith(".0") else text


class Sketch:
    def __init__(self, name, width, height, title, desc, rough=1.0):
        self.name = name
        self.width = width
        self.height = height
        self.title = title
        self.desc = desc
        self.rough = rough
        self.rng = random.Random(name)
        self.defs = []
        self.parts = []
        self.warnings = []
        self._clip = 0

    def _j(self, amount):
        return self.rng.uniform(-amount, amount)

    def _bezier(self, x1, y1, x2, y2, dev, bow):
        length = math.hypot(x2 - x1, y2 - y1) or 1.0
        nx, ny = -(y2 - y1) / length, (x2 - x1) / length
        sx, sy = x1 + self._j(dev * 0.5), y1 + self._j(dev * 0.5)
        ex, ey = x2 + self._j(dev * 0.5), y2 + self._j(dev * 0.5)
        bend = self._j(dev) * bow
        c1x = x1 + (x2 - x1) * 0.3 + nx * bend + self._j(dev * 0.4)
        c1y = y1 + (y2 - y1) * 0.3 + ny * bend + self._j(dev * 0.4)
        c2x = x1 + (x2 - x1) * 0.72 + nx * bend * 0.7 + self._j(dev * 0.4)
        c2y = y1 + (y2 - y1) * 0.72 + ny * bend * 0.7 + self._j(dev * 0.4)
        return (
            f"M{_f(sx)} {_f(sy)} C{_f(c1x)} {_f(c1y)} {_f(c2x)} {_f(c2y)} "
            f"{_f(ex)} {_f(ey)}"
        )

    def _path(self, d, color, width, opacity=1.0, dash=None):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        alpha = f' stroke-opacity="{_f(opacity)}"' if opacity < 1 else ""
        self.parts.append(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{_f(width)}" '
            f'stroke-linecap="round" stroke-linejoin="round"{alpha}{extra}/>'
        )

    def line(self, x1, y1, x2, y2, color=INK, width=1.8, passes=2, bow=1.0, dash=None):
        length = math.hypot(x2 - x1, y2 - y1)
        dev = min(3.2, 0.014 * length + 0.9) * self.rough
        for k in range(passes):
            d = self._bezier(x1, y1, x2, y2, dev, bow)
            if k == 0:
                self._path(d, color, width, dash=dash)
            else:
                self._path(d, color, width * 0.65, 0.5, dash=dash)

    def box(self, x, y, w, h, color=INK, width=1.8, passes=2, over=4):
        corners = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        for k in range(4):
            (ax, ay), (bx, by) = corners[k], corners[(k + 1) % 4]
            length = math.hypot(bx - ax, by - ay) or 1.0
            ux, uy = (bx - ax) / length, (by - ay) / length
            o1 = over * self.rng.uniform(0.2, 1.0)
            o2 = over * self.rng.uniform(0.2, 1.0)
            self.line(
                ax - ux * o1,
                ay - uy * o1,
                bx + ux * o2,
                by + uy * o2,
                color,
                width,
                passes if self.rng.random() < 0.7 else 1,
            )

    def ellipse(self, cx, cy, rx, ry, color=INK, width=1.8, passes=2):
        for k in range(passes):
            start = self.rng.uniform(0, math.tau)
            steps = 18
            sweep = math.tau + self.rng.uniform(0.15, 0.45)
            pts = []
            for i in range(steps + 1):
                a = start + sweep * i / steps
                wob = 1 + self._j(0.06 * self.rough)
                pts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a)))
            d = f"M{_f(pts[0][0])} {_f(pts[0][1])}"
            for i in range(1, len(pts) - 1):
                mx = (pts[i][0] + pts[i + 1][0]) / 2
                my = (pts[i][1] + pts[i + 1][1]) / 2
                d += f" Q{_f(pts[i][0])} {_f(pts[i][1])} {_f(mx)} {_f(my)}"
            if k == 0:
                self._path(d, color, width)
            else:
                self._path(d, color, width * 0.6, 0.45)

    def dot(self, cx, cy, r=3.2, color=INK):
        self.parts.append(
            f'<circle cx="{_f(cx + self._j(0.4))}" cy="{_f(cy + self._j(0.4))}" '
            f'r="{_f(r)}" fill="{color}"/>'
        )

    def curve(self, points, color=INK, width=1.6, passes=1, dash=None):
        for k in range(passes):
            pts = [(px + self._j(1.2 * self.rough), py + self._j(1.2 * self.rough)) for px, py in points]
            d = f"M{_f(pts[0][0])} {_f(pts[0][1])}"
            if len(pts) == 2:
                d += f" L{_f(pts[1][0])} {_f(pts[1][1])}"
            else:
                for i in range(1, len(pts) - 1):
                    if i == len(pts) - 2:
                        d += f" Q{_f(pts[i][0])} {_f(pts[i][1])} {_f(pts[i + 1][0])} {_f(pts[i + 1][1])}"
                    else:
                        mx = (pts[i][0] + pts[i + 1][0]) / 2
                        my = (pts[i][1] + pts[i + 1][1]) / 2
                        d += f" Q{_f(pts[i][0])} {_f(pts[i][1])} {_f(mx)} {_f(my)}"
            if k == 0:
                self._path(d, color, width, dash=dash)
            else:
                self._path(d, color, width * 0.6, 0.45, dash=dash)

    def head(self, x, y, angle, color=INK, width=1.6, size=9):
        for side in (-1, 1):
            a = angle + math.pi + side * math.radians(26 + self._j(5))
            length = size * self.rng.uniform(0.85, 1.15)
            self.line(x, y, x + length * math.cos(a), y + length * math.sin(a), color, width, 1, 0.3)

    def arrow(self, points, color=INK, width=1.6, dash=None):
        self.curve(points, color, width, 1, dash)
        (ax, ay), (bx, by) = points[-2], points[-1]
        self.head(bx, by, math.atan2(by - ay, bx - ax), color, width)

    def hatch(self, x, y, w, h, color=SOFT, gap=6, angle=-50, width=0.9):
        self._clip += 1
        cid = f"{self.name}-clip{self._clip}"
        self.defs.append(
            f'<clipPath id="{cid}"><rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}"/></clipPath>'
        )
        rad = math.radians(angle)
        dx, dy = math.cos(rad), math.sin(rad)
        span = w + h
        strokes = []
        t = -span
        while t < span:
            cx = x + w / 2 + t * -dy
            cy = y + h / 2 + t * dx
            strokes.append(
                self._bezier(cx - dx * span, cy - dy * span, cx + dx * span, cy + dy * span, 0.9, 0.5)
            )
            t += gap * self.rng.uniform(0.8, 1.25)
        body = "".join(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{_f(width)}" '
            f'stroke-linecap="round" stroke-opacity="0.55"/>'
            for d in strokes
        )
        self.parts.append(f'<g clip-path="url(#{cid})">{body}</g>')

    def marker(self, x1, y, x2, color=HIGHLIGHT, width=13):
        d = self._bezier(x1, y, x2, y + self._j(1.5), 1.2, 0.4)
        self.parts.append(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{_f(width)}" '
            f'stroke-linecap="round" stroke-opacity="0.6"/>'
        )

    def tick(self, x, y, color=INK, size=10, width=2.0):
        self.curve([(x - size * 0.5, y - size * 0.1), (x - size * 0.15, y + size * 0.4), (x + size * 0.7, y - size * 0.7)], color, width)

    def cross(self, x, y, color=RED, size=9, width=2.0):
        self.line(x - size / 2, y - size / 2, x + size / 2, y + size / 2, color, width, 1, 0.4)
        self.line(x + size / 2, y - size / 2, x - size / 2, y + size / 2, color, width, 1, 0.4)

    def strike(self, x1, y, x2, color=RED, width=2):
        self.line(x1, y + self._j(1.5), x2, y + self._j(1.5), color, width, 1, 0.5)
        self.line(x1 + 3, y + 3 + self._j(1), x2 - 2, y - 2 + self._j(1), color, width * 0.8, 1, 0.5)

    def text(self, x, y, value, font=HAND, size=15, color=INK, anchor="start", tilt=None, weight=None, italic=False):
        if tilt is None:
            tilt = self._j(1.4) if font == HAND else 0.0
        self._track(x, y, value, font, size, anchor)
        lines = value.split("\n")
        rot = f' transform="rotate({_f(tilt)} {_f(x)} {_f(y)})"' if abs(tilt) > 0.05 else ""
        extra = ""
        if weight:
            extra += f' font-weight="{weight}"'
        if italic:
            extra += ' font-style="italic"'
        spans = "".join(
            f'<tspan x="{_f(x)}" dy="{0 if i == 0 else _f(size * 1.25)}">{escape(line)}</tspan>'
            for i, line in enumerate(lines)
        )
        self.parts.append(
            f'<text x="{_f(x)}" y="{_f(y)}" font-family="{escape(font, {chr(39): "&apos;"})}" '
            f'font-size="{_f(size)}" fill="{color}" text-anchor="{anchor}" xml:space="preserve" '
            f'style="white-space:pre"{extra}{rot}>{spans}</text>'
        )

    @staticmethod
    def measure(value, font, size):
        factor = {MONO: 0.6, HAND: 0.56}.get(font, 0.5)
        return max(len(line) for line in value.split("\n")) * size * factor

    def _track(self, x, y, value, font, size, anchor):
        w = self.measure(value, font, size)
        left = {"start": x, "middle": x - w / 2, "end": x - w}[anchor]
        bottom = y + size * 1.25 * value.count("\n")
        if left < 2 or left + w > self.width - 2 or y - size < 0 or bottom > self.height - 2:
            self.warnings.append(f"{self.name}: text out of bounds: {value!r}")

    def mark(self, x, y, value, start, end, size=13, color=RED, width=1.4):
        cw = size * 0.6
        cx = x + (start + end) / 2 * cw
        self.ellipse(cx, y - size * 0.32, (end - start) / 2 * cw + 7, size * 0.85, color, width, 1)

    def under(self, x, y, value, start, end, size=13, color=RED, width=1.6):
        cw = size * 0.6
        self.line(x + start * cw - 2, y + 5, x + end * cw + 2, y + 4, color, width, 1, 0.6)

    def cut(self, x, y, start, end, size=13, color=RED, width=1.8):
        cw = size * 0.6
        self.strike(x + start * cw - 2, y - size * 0.35, x + end * cw + 2, color, width)

    def code(self, x, y, value, size=13, color=INK, anchor="start"):
        self.text(x, y, value, MONO, size, color, anchor, 0.0)

    def note(self, x, y, value, color=RED, size=14.5, anchor="start", tilt=None):
        self.text(x, y, value, HAND, size, color, anchor, tilt)

    def svg(self):
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
            f'role="img" aria-labelledby="{self.name}-title {self.name}-desc">\n'
            f'  <title id="{self.name}-title">{escape(self.title)}</title>\n'
            f'  <desc id="{self.name}-desc">{escape(self.desc)}</desc>\n'
            f"  {defs}\n"
            f'  <rect width="{self.width}" height="{self.height}" fill="{PAPER}"/>\n  '
            + "\n  ".join(self.parts)
            + "\n</svg>\n"
        )
