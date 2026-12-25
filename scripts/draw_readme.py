"""Draw the README figures: python3 scripts/draw_readme.py

Plain animated SVG in a light and a dark version, without dependencies.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

Theme = dict[str, Any]
Colors = tuple[str, str, str]
Point = Sequence[float]

OUT = Path(__file__).resolve().parents[1] / "docs" / "images"
FONT = "ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

THEMES: dict[str, Theme] = {
    "light": {
        "sky": ("#cddcfa", "#f3f7ff"),
        "grid": "#b7c9ee",
        "surface": "#ffffff",
        "ink": "#14203a",
        "muted": "#4c5b78",
        "hairline": "#dfe4ec",
        "accent": "#257de0",
        "trace": "#94abd8",
        "tile": ("#ffffff", "#d5dff2", "#bccae6"),
        "off": ("#e6ecf7", "#c9d4e8", "#b3c0d8"),
    },
    "dark": {
        "sky": ("#111a30", "#0d1117"),
        "grid": "#1d2946",
        "surface": "#0d1117",
        "ink": "#f0f4ff",
        "muted": "#a3b1cc",
        "hairline": "#2a2f37",
        "accent": "#338ced",
        "trace": "#3d5a8f",
        "tile": ("#24335a", "#1a2646", "#131d37"),
        "off": ("#33425f", "#27334d", "#1e283f"),
    },
}
# top, front, side
BLUE = ("#7db4f7", "#338ced", "#1f62b0")
NAVY = ("#4a5f8c", "#33466e", "#243353")
WHITE = ("#ffffff", "#f3f6fc", "#c9d3e6")
GREEN = ("#7fe0a0", "#2fb85f", "#1f8a44")
ORANGE = ("#ffb38a", "#f47230", "#bb4f18")
VIOLET = ("#b3a2f7", "#7c5fe8", "#5a40bd")
RED = ("#ffb1ad", "#e5534b", "#b3352e")
PAPER_INK, PAPER_MUTED = "#1b2333", "#5c6880"


class Scene:
    """Boxes in a fixed parallel projection: x runs right, y towards the reader, z up."""

    def __init__(
        self,
        origin: tuple[float, float],
        x: tuple[float, float] = (46, 8),
        y: tuple[float, float] = (-26, 22),
        z: float = 44,
    ) -> None:
        self.origin, self.x, self.y, self.z = origin, x, y, z

    def at(self, x: float, y: float, z: float = 0.0) -> tuple[float, float]:
        ox, oy = self.origin
        return (
            round(ox + x * self.x[0] + y * self.y[0], 1),
            round(oy + x * self.x[1] + y * self.y[1] - z * self.z, 1),
        )

    def face(self, corners: Sequence[Point], fill: str, extra: str = "") -> str:
        points = " ".join("{},{}".format(*self.at(*c)) for c in corners)
        return f'<polygon points="{points}" fill="{fill}"{extra}/>'

    def box(self, x: Point, y: Point, z: Point, colors: Colors) -> str:
        (x0, x1), (y0, y1), (z0, z1) = x, y, z
        top, front, side = colors
        return (
            self.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top)
            + self.face([(x1, y0, z1), (x1, y1, z1), (x1, y1, z0), (x1, y0, z0)], side)
            + self.face([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], front)
        )

    def write(
        self,
        x: float,
        y: float,
        z: float,
        words: str,
        size: float,
        fill: str,
        weight: int = 400,
        anchor: str = "start",
    ) -> str:
        """Text lying on a front face."""
        px, py = self.at(x, y, z)
        slope = round(self.x[1] / self.x[0], 3)
        return (
            f'<text transform="matrix(1 {slope} 0 1 {px} {py})" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{words}</text>'
        )

    def line(self, points: Sequence[Point], stroke: str, width: float = 2, extra: str = "") -> str:
        path = "M" + "L".join("{} {}".format(*self.at(*p)) for p in points)
        return (
            f'<path d="{path}" fill="none" stroke="{stroke}" stroke-width="{width}" '
            f'stroke-linejoin="round" stroke-linecap="round"{extra}/>'
        )

    def trace(self, points: Sequence[Point], color: str, light: str, delay: float = 0.0) -> str:
        """A line on the floor with a light running along it."""
        pulse = (
            f' class="pulse" style="animation-delay:-{delay}s" pathLength="100" '
            'stroke-dasharray="10 90"'
        )
        return self.line(points, color, 6) + self.line(points, light, 6, pulse)


def label(point: tuple[float, float], name: str, note: str, t: Theme) -> str:
    """Upright text over an object."""
    x, y = point
    return (
        f'<text x="{x}" y="{y}" font-size="22" font-weight="700" fill="{t["ink"]}" '
        f'text-anchor="middle">{name}</text>'
        f'<text x="{x}" y="{y + 22}" font-size="17" fill="{t["muted"]}" '
        f'text-anchor="middle">{note}</text>'
    )


def person(s: Scene, x: float, y: float, colors: Colors) -> str:
    """A figure made of a box and a ball."""
    px, py = s.at(x, y, 2.05)
    return (
        s.box((x - 0.42, x + 0.42), (y - 0.3, y + 0.3), (0, 1.5), colors)
        + f'<circle cx="{px}" cy="{py}" r="19" fill="#f2c6a0"/>'
        f'<path d="M{px - 19} {py}a19 19 0 0 1 38 0q-19 -12 -38 0" fill="#4b3326"/>'
    )


STYLE = (
    ".pulse{animation:pulse 3.2s linear infinite}"
    "@keyframes pulse{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}"
    ".blink{animation:blink 2.4s ease-in-out infinite alternate}"
    "@keyframes blink{from{opacity:.3}to{opacity:1}}"
    ".hover{animation:hover 3s ease-in-out infinite alternate}"
    "@keyframes hover{from{transform:translateY(3px)}to{transform:translateY(-6px)}}"
)


def svg(width: float, height: int, words: str, body: str, style: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="{words}" font-family="{FONT}"><style>{style}'
        "@media (prefers-reduced-motion:reduce){*{animation-play-state:paused!important}}"
        f"</style>\n{body}\n</svg>\n"
    )


def stage(t: Theme, s: Scene, height: int, parts: list[str], words: str, style: str = "") -> str:
    """A scene on a grid floor inside a rounded frame."""
    floor = []
    for i in range(-22, 23, 2):
        floor.append(s.line([(i, -13, -0.6), (i, 13, -0.6)], t["grid"], 1))
    for i in range(-13, 14, 2):
        floor.append(s.line([(-22, i, -0.6), (22, i, -0.6)], t["grid"], 1))
    body = [
        '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop stop-color="{t["sky"][0]}"/><stop offset="1" stop-color="{t["sky"][1]}"/>'
        f'</linearGradient><clipPath id="frame"><rect width="1200" height="{height}" rx="18"/>'
        "</clipPath></defs>",
        f'<g clip-path="url(#frame)"><rect width="1200" height="{height}" fill="url(#sky)"/>',
        *floor,
        *parts,
        "</g>",
    ]
    return svg(1200, height, words, "\n".join(body), STYLE + style)


def save(figures: dict[str, Callable[[Theme], str]]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, draw in figures.items():
        for theme, colors in THEMES.items():
            (OUT / f"{name}-{theme}.svg").write_text(draw(colors), encoding="utf-8")


COLUMNS, ROWS = 16, 8
# Pages found by meaning lie together, pages found by a word are scattered. Two are found by both.
MEANING = {
    (5, 3): 1.0,
    (6, 3): 1.5,
    (6, 4): 1.9,
    (7, 4): 1.4,
    (7, 3): 1.1,
    (5, 4): 0.9,
    (8, 5): 0.7,
}
WORDS = {
    (2, 1): 0.9,
    (6, 4): 1.2,
    (7, 4): 1.0,
    (11, 2): 1.1,
    (13, 6): 0.8,
    (3, 6): 0.7,
    (10, 5): 0.6,
}


def pages(s: Scene, t: Theme) -> str:
    parts = [s.box((-7.6, 4.0), (-3.4, 3.4), (-0.35, 0), t["tile"])]
    for row in range(ROWS):
        for column in range(COLUMNS):
            x, y = -7.2 + column * 0.7, -3.05 + row * 0.8
            place = (column, row)
            colors, height = t["off"], 0.16
            if place in MEANING and place in WORDS:
                colors, height = GREEN, MEANING[place] + WORDS[place] * 0.5
            elif place in MEANING:
                colors, height = BLUE, MEANING[place]
            elif place in WORDS:
                colors, height = ORANGE, WORDS[place]
            block = s.box((x, x + 0.52), (y, y + 0.56), (0, height), colors)
            if height > 0.5:
                delay = round((column * 3 + row * 5) % 7 * 0.8, 1)
                block = f'<g class="grow" style="animation-delay:-{delay}s">{block}</g>'
            parts.append(block)
    return "".join(parts)


def hero(t: Theme) -> str:
    s = Scene((640, 268))
    parts = [
        s.trace([(-13.5, 0, -0.35), (-7.6, 0, -0.35)], t["trace"], "#5fb0ff"),
        s.trace([(4.0, 0, -0.35), (12.5, 0, -0.35)], t["trace"], "#5fe39a", 1.6),
    ]
    # The question
    ask = s.box((-12.9, -8.7), (-0.18, 0.18), (0.5, 2.3), WHITE)
    ask += s.write(-12.6, 0.18, 1.62, "How much is", 18, PAPER_INK, 600)
    ask += s.write(-12.6, 0.18, 1.12, "Computer Science?", 18, PAPER_INK, 600)
    parts.append(f'<g class="hover">{ask}</g>')
    parts.append(pages(s, t))
    # The gate
    x = 5.9
    beam = [(x, -1.2, -0.3), (x, 1.2, -0.3), (x, 1.2, 2.1), (x, -1.2, 2.1)]
    parts += [
        s.box((x - 0.3, x + 0.3), (-1.6, -1.2), (-0.5, 2.1), BLUE),
        s.face(beam, "#5fb0ff", ' class="blink"'),
        s.box((x - 0.3, x + 0.3), (1.2, 1.6), (-0.5, 2.1), BLUE),
        s.box((x - 0.95, x + 0.95), (-1.8, 1.8), (2.1, 2.85), BLUE),
        s.write(x, 1.8, 2.32, "SURE?", 18, "#ffffff", 800, "middle"),
    ]
    # The answer
    reply = s.box((7.8, 11.3), (-0.18, 0.18), (0.2, 2.9), WHITE)
    reply += s.write(8.1, 0.18, 2.3, "ANSWER", 15, PAPER_MUTED, 800)
    for z, end in ((1.85, 10.9), (1.5, 10.5)):
        bar = [(8.1, 0.18, z), (end, 0.18, z), (end, 0.18, z + 0.16), (8.1, 0.18, z + 0.16)]
        reply += s.face(bar, "#c3cde0")
    source = [(8.1, 0.18, 0.55), (10.4, 0.18, 0.55), (10.4, 0.18, 1.1), (8.1, 0.18, 1.1)]
    reply += s.face(source, "#d3f2dc") + s.write(
        8.25, 0.18, 0.74, "source linked", 15, "#17693a", 700
    )
    parts.append(f'<g class="hover" style="animation-delay:-1.5s">{reply}</g>')
    # What the colours mean
    for i, (colors, words) in enumerate(
        (
            (BLUE, "found by meaning"),
            (ORANGE, "found by exact word"),
            (GREEN, "found by both, ranked first"),
        )
    ):
        px, py = 60, 372 + i * 30
        parts.append(
            f'<rect x="{px}" y="{py}" width="18" height="18" rx="4" fill="{colors[1]}"/>'
            f'<text x="{px + 28}" y="{py + 15}" font-size="18" fill="{t["ink"]}">{words}</text>'
        )
    style = (
        ".grow{animation:grow 5.6s ease-in-out infinite}"
        "@keyframes grow{0%,30%,100%{transform:translateY(0)}15%{transform:translateY(-9px)}}"
    )
    words = (
        "A question searches a field of pages. Pages found by meaning are blue, pages found by an "
        "exact word are orange, pages found by both are green and ranked first. A gate asks "
        "whether the match is sure enough, then an answer appears with its source linked."
    )
    return stage(t, s, 480, parts, words, style)


# Similarity ranges measured for backend/app/core/config.py
RANGES = [
    ("Questions the site cannot answer", 0.521, 0.579, ORANGE[1]),
    ("Questions it can answer", 0.613, 0.781, BLUE[1]),
]
GATE = 0.60


def gate(t: Theme) -> str:
    left, right, height = 420, 1130, 250

    def place(value: float) -> float:
        return round(left + (right - left) * (value - 0.5) / 0.3, 1)

    parts = [f'<rect width="1200" height="{height}" fill="{t["surface"]}"/>']
    for tick in (0.5, 0.6, 0.7, 0.8):
        x = place(tick)
        parts.append(
            f'<path d="M{x} 48V200" stroke="{t["hairline"]}"/>'
            f'<text x="{x}" y="228" font-size="17" fill="{t["muted"]}" '
            f'text-anchor="middle">{tick:.2f}</text>'
        )
    for i, (name, low, high, color) in enumerate(RANGES):
        y = 92 + i * 66
        parts.append(
            f'<text x="24" y="{y + 7}" font-size="21" font-weight="600" '
            f'fill="{t["ink"]}">{name}</text>'
            f'<path d="M{place(low)} {y}H{place(high)}" stroke="{color}" stroke-width="16"/>'
        )
        for value, anchor in ((low, "start"), (high, "end")):
            parts.append(
                f'<text x="{place(value)}" y="{y - 15}" font-size="17" fill="{t["muted"]}" '
                f'text-anchor="{anchor}">{value:.3f}</text>'
            )
    x = place(GATE)
    parts.append(
        f'<path d="M{x} 40V200" stroke="{t["ink"]}" stroke-width="2.5"/>'
        f'<text x="{x}" y="28" font-size="18" font-weight="700" fill="{t["ink"]}" '
        f'text-anchor="middle">gate at {GATE:.2f}</text>'
    )
    words = (
        "Best similarity score of a question. Questions the site cannot answer score 0.521 to "
        "0.579, questions it can answer score 0.613 to 0.781. The gate sits between them at 0.60."
    )
    return svg(1200, height, words, "\n".join(parts))


if __name__ == "__main__":
    save({"readme-hero": hero, "readme-gate": gate})
