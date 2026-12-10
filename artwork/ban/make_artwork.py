#!/usr/bin/env python3
"""Makes the printed board artwork from the 9 x 9 master.

shogi-9x9-transparent.svg is the master: the approved artwork, black on a
transparent background. This script copies its grid sizes, line widths, star
points and outlined Yuji Syuku lettering into the other boards, so that every
board has the same squares and the same look:

  minishogi-5x5-transparent.svg   5 x 5, black on transparent
  shogi-9x9-wood.svg              9 x 9, black on a printed wood background
  minishogi-5x5-wood.svg          5 x 5, black on a printed wood background
  shogi-9x9-solid.svg             9 x 9, black on the wood's base color, no grain
  minishogi-5x5-solid.svg         5 x 5, black on the wood's base color, no grain

With --png and --pdf it also writes a 300 dpi PNG and a PDF of each board,
the master included, with rsvg-convert (from librsvg).

Run it from anywhere:

    python3 artwork/ban/make_artwork.py --png --pdf
"""

from __future__ import annotations

import argparse
import math
import random
import re
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
MASTER = HERE / "shogi-9x9-transparent.svg"

# The sizes of the master, in mm. The squares are the standard board: a grid
# of 317 x 348 mm for 9 x 9 squares. The script checks these against the master.
MARGIN = 13.0  # from the artwork edge to the grid, room for the coordinates
CELL_WIDTH = 317 / 9
CELL_DEPTH = 348 / 9
THIN_LINE = 0.42
THICK_LINE = 0.84  # the front and back edges of the grid
STAR_RADIUS = 1.05
MASTER_SIZE = (343.0, 374.0)

DPI = 300
WOOD_SEED = 1137  # the same grain every run

ARABIC = "123456789"
KANJI = "一二三四五六七八九"


class Board(NamedTuple):
    """One board to make."""

    name: str
    title: str
    columns: int
    rows: int
    stars: tuple[tuple[int, int], ...]  # (column line, row line) of each star point


SHOGI = Board("shogi-9x9", "Shogi board, 9 x 9", 9, 9, ((3, 3), (6, 3), (3, 6), (6, 6)))
# Minishogi boards have no star points.
MINISHOGI = Board("minishogi-5x5", "Minishogi board, 5 x 5", 5, 5, ())


class Glyph(NamedTuple):
    """One outlined label of the master."""

    label: str
    turned: bool  # in a rotate(180) group: reads from the far side
    path: str  # the d attribute
    x: float  # translate x
    y: float  # translate y
    scale: str  # the scale() arguments, kept as written


GLYPH = re.compile(
    r'<g data-label="(?P<label>[^"]+)" data-font="[^"]*"(?P<turn> transform="rotate\(180\)")?>'
    r'<path fill="#000000" d="(?P<d>[^"]+)" '
    r'transform="translate\((?P<x>[-\d.]+) (?P<y>[-\d.]+)\) scale\((?P<scale>[^)]+)\)"/></g>'
)


def read_master() -> dict[tuple[str, bool], Glyph]:
    """Reads the master's lettering and checks its size.

    Returns:
        Each glyph, by (label, turned).
    """
    text = MASTER.read_text(encoding="utf-8")
    size = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', text)
    if not size or (float(size[1]), float(size[2])) != MASTER_SIZE:
        sys.exit(f"{MASTER.name}: expected a {MASTER_SIZE[0]:g} x {MASTER_SIZE[1]:g} mm viewBox")
    glyphs = {}
    for match in GLYPH.finditer(text):
        glyph = Glyph(
            match["label"],
            bool(match["turn"]),
            match["d"],
            float(match["x"]),
            float(match["y"]),
            match["scale"],
        )
        glyphs[(glyph.label, glyph.turned)] = glyph
    if len(glyphs) != 2 * (len(ARABIC) + len(KANJI)):
        sys.exit(f"{MASTER.name}: expected 36 outlined labels, found {len(glyphs)}")
    return glyphs


def size_of(board: Board) -> tuple[float, float]:
    """The width and depth of a board's artwork, in mm."""
    return (
        2 * MARGIN + board.columns * CELL_WIDTH,
        2 * MARGIN + board.rows * CELL_DEPTH,
    )


def number(value: float) -> str:
    """Formats a length in mm, to 0.1 micrometer."""
    return f"{value:.4f}".rstrip("0").rstrip(".")


# --- The grid and lettering ---------------------------------------------------------


def grid(board: Board) -> list[str]:
    """The grid lines and star points, as in the master."""
    left, top = MARGIN, MARGIN
    right = left + board.columns * CELL_WIDTH
    bottom = top + board.rows * CELL_DEPTH
    lines = ['<g id="grid" fill="none" stroke="#000000">']
    for column in range(1, board.columns):
        x = number(left + column * CELL_WIDTH)
        lines.append(
            f'<path d="M {x} {number(top)} V {number(bottom)}" stroke-width="{THIN_LINE}"/>'
        )
    for row in range(1, board.rows):
        y = number(top + row * CELL_DEPTH)
        lines.append(
            f'<path d="M {number(left)} {y} H {number(right)}" stroke-width="{THIN_LINE}"/>'
        )
    for x in (left, right):
        lines.append(
            f'<path d="M {number(x)} {number(top)} V {number(bottom)}" stroke-width="{THIN_LINE}"/>'
        )
    for y in (top, bottom):
        edge = f"M {number(left)} {number(y)} H {number(right)}"
        lines.append(f'<path d="{edge}" stroke-width="{THICK_LINE}"/>')
    lines.append("</g>")
    for column, row in board.stars:
        x = number(left + column * CELL_WIDTH)
        y = number(top + row * CELL_DEPTH)
        lines.append(f'<circle cx="{x}" cy="{y}" r="{STAR_RADIUS}" fill="#000000"/>')
    return lines


def lettering(board: Board, glyphs: dict[tuple[str, bool], Glyph]) -> list[str]:
    """The coordinates, placed as in the master.

    Files (Arabic numerals) run from the board's column count on the left to
    1 on the right, below the grid and, turned, above it. Ranks (kanji) run
    from 一 at the back, on the left and, turned, on the right. Each glyph
    keeps its offset from the middle of its square, so it sits exactly as in
    the master.
    """
    width, depth = size_of(board)
    master_width, master_depth = MASTER_SIZE
    # Moving the bottom edge moves the labels below the grid with it.
    bottom_shift = depth - master_depth
    lines = ['<g id="coordinates">']
    for column in range(board.columns):
        label = str(board.columns - column)
        master_column = 9 - int(label)
        shift = (column - master_column) * CELL_WIDTH
        upright = glyphs[(label, False)]
        turned = glyphs[(label, True)]
        lines.append(place(upright, upright.x + shift, upright.y + bottom_shift, False))
        # In a turned group, x runs the other way.
        lines.append(place(turned, turned.x - shift, turned.y, True))
    for row in range(board.rows):
        upright = glyphs[(KANJI[row], False)]
        turned = glyphs[(KANJI[row], True)]
        lines.append(place(upright, upright.x, upright.y, False))
        # The right edge moves with the width; in a turned group, x runs the other way.
        lines.append(place(turned, turned.x + (master_width - width), turned.y, True))
    lines.append("</g>")
    return lines


def place(glyph: Glyph, x: float, y: float, turned: bool) -> str:
    """One label group, written as the master writes it."""
    turn = ' transform="rotate(180)"' if turned else ""
    return (
        f'<g data-label="{glyph.label}"{turn}><path fill="#000000" d="{glyph.path}" '
        f'transform="translate({x:.9f} {y:.9f}) scale({glyph.scale})"/></g>'
    )


# --- Wood -------------------------------------------------------------------------

# Pale straight-grained wood (柾目), like a light kaya or hinoki board.
WOOD_BASE = (242, 222, 170)
WOOD_DARK_GRAIN = ((217, 182, 120), (222, 190, 131), (228, 199, 143), (210, 172, 108))
WOOD_LIGHT_BAND = (248, 233, 192)
WOOD_DARK_BAND = (232, 204, 148)


def hex_color(rgb: tuple[float, float, float]) -> str:
    """Formats a color as #RRGGBB, each channel clamped to 0 to 255."""
    return "#" + "".join(f"{max(0, min(255, round(c))):02X}" for c in rgb)


class Drift:
    """The slow sideways drift that all grain lines share, so that they never cross.

    Each line adds a small sway of its own, less than half the space to its
    neighbors.
    """

    def __init__(self, rng: random.Random, width: float):
        """Draws the drift for a board of this width."""
        self.width = width
        self.waves = [
            (rng.uniform(1.2, 2.2), rng.uniform(260, 520), rng.uniform(0, 2 * math.pi)),
            (rng.uniform(0.4, 0.9), rng.uniform(90, 180), rng.uniform(0, 2 * math.pi)),
        ]
        # The drift leans a little differently across the board.
        self.lean = rng.uniform(-0.004, 0.004)

    def at(self, x: float, y: float) -> float:
        """The sideways offset, in mm, of the grain at (x, y)."""
        across = 2 * math.pi * x / (self.width * 1.7)
        offset = sum(
            amplitude * math.sin(2 * math.pi * y / length + phase + across)
            for amplitude, length, phase in self.waves
        )
        return offset + self.lean * y * (x / self.width - 0.5)


def wavy_line(x: float, depth: float, rng: random.Random, drift: Drift, sway: float) -> str:
    """A grain line from the back edge to the front edge, as a smooth path."""
    phase = rng.uniform(0, 2 * math.pi)
    length = rng.uniform(70, 160)
    step = 8.0
    points = []
    y = -4.0
    while y <= depth + 4.0 + step:
        offset = drift.at(x, y) + sway * math.sin(2 * math.pi * y / length + phase)
        points.append((x + offset, y))
        y += step
    # Catmull-Rom through the points, written as cubic Bezier curves.
    parts = [f"M {points[0][0]:.2f} {points[0][1]:.2f}"]
    for index in range(1, len(points)):
        p0 = points[max(index - 2, 0)]
        p1 = points[index - 1]
        p2 = points[index]
        p3 = points[min(index + 1, len(points) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        parts.append(f"C {c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}")
    return " ".join(parts)


def fades(rng: random.Random, depth: float, count: int) -> list[str]:
    """Stroke gradients that make a grain line stronger and fainter along its length.

    One set for each grain color: gradient strokes print everywhere, where
    masks do not.
    """
    patterns = []
    for _ in range(count):
        pattern = []
        for _ in range(9):
            strong = rng.random() < 0.8
            pattern.append(rng.uniform(0.25, 1.0) if strong else rng.uniform(0.0, 0.2))
        patterns.append(pattern)
    gradients = []
    for color_index, rgb in enumerate(WOOD_DARK_GRAIN):
        color = hex_color(rgb)
        for index, pattern in enumerate(patterns):
            stops = "".join(
                f'<stop offset="{stop / 8:.3f}" stop-color="{color}" '
                f'stop-opacity="{strength:.2f}"/>'
                for stop, strength in enumerate(pattern)
            )
            gradients.append(
                f'<linearGradient id="grain-{color_index}-{index}" gradientUnits="userSpaceOnUse" '
                f'x1="0" y1="0" x2="0" y2="{number(depth)}">{stops}</linearGradient>'
            )
    return gradients


GRAIN_FADES = 12


def wood(width: float, depth: float) -> list[str]:
    """A wood background that covers the whole artwork, all in plain vector shapes.

    No filters or embedded images, so that a print shop's software prints it
    as it looks here. The grain runs from the back of the board to the front.
    The lines are wider apart on the left and close together on the right, as
    on a quarter-sawn (柾目) board.
    """
    rng = random.Random(WOOD_SEED)
    drift = Drift(rng, width)

    # Broad, soft changes of tone across the board.
    stops = []
    for index in range(15):
        change = rng.uniform(-7, 6)
        color = hex_color(tuple(c + change for c in WOOD_BASE))
        stops.append(f'<stop offset="{index / 14:.3f}" stop-color="{color}"/>')
    defs = [
        '<linearGradient id="wood-tone" x1="0" y1="0" x2="1" y2="0">'
        + "".join(stops)
        + "</linearGradient>"
    ]
    defs += fades(rng, depth, GRAIN_FADES)
    lines = ['<g id="wood">', "<defs>" + "".join(defs) + "</defs>"]
    lines.append(
        f'<rect x="0" y="0" width="{number(width)}" height="{number(depth)}" '
        'fill="url(#wood-tone)"/>'
    )

    # Wide bands of lighter and darker wood.
    x = rng.uniform(0, 8)
    while x < width:
        band = rng.uniform(4, 16)
        color = WOOD_LIGHT_BAND if rng.random() < 0.5 else WOOD_DARK_BAND
        opacity = rng.uniform(0.18, 0.4)
        path = wavy_line(x, depth, rng, drift, sway=rng.uniform(0.2, 0.6))
        lines.append(
            f'<path d="{path}" fill="none" stroke="{hex_color(color)}" '
            f'stroke-width="{band:.2f}" stroke-opacity="{opacity:.2f}"/>'
        )
        x += band * rng.uniform(0.9, 1.8)

    # Fine grain lines, closer together toward the right. Each is a soft halo
    # and a thin core, with the same fade, so that it looks drawn into the wood.
    x = rng.uniform(0.5, 2)
    while x < width:
        across = x / width
        spacing = 3.6 - 2.5 * across**1.6  # about 3.6 mm on the left, 1.1 mm on the right
        color = f"url(#grain-{rng.randrange(len(WOOD_DARK_GRAIN))}-{rng.randrange(GRAIN_FADES)})"
        core = rng.uniform(0.12, 0.35) if rng.random() < 0.85 else rng.uniform(0.4, 0.7)
        opacity = rng.uniform(0.35, 0.75)
        path = wavy_line(x, depth, rng, drift, sway=min(0.35 * spacing, 0.6))
        lines.append(f'<g stroke="{color}" fill="none" stroke-linecap="round">')
        lines.append(
            f'<path d="{path}" stroke-width="{core * 4:.2f}" '
            f'stroke-opacity="{opacity * 0.18:.3f}"/>'
        )
        lines.append(f'<path d="{path}" stroke-width="{core:.2f}" stroke-opacity="{opacity:.2f}"/>')
        lines.append("</g>")
        x += spacing * rng.uniform(0.7, 1.3)

    lines.append("</g>")
    return lines


# --- Files ------------------------------------------------------------------------


BACKGROUNDS = {
    "transparent": "no background: everything that is not black is transparent",
    "wood": "a printed wood background covers the whole artwork",
    "solid": "a solid wood-colored background covers the whole artwork",
}


def document(board: Board, glyphs: dict, kind: str) -> str:
    """The SVG text of one board.

    Args:
        board: The board.
        glyphs: The master's lettering, from read_master().
        kind: The background: "transparent", "wood" (with grain) or "solid"
            (the wood's base color, no grain).
    """
    width, depth = size_of(board)
    grid_width = board.columns * CELL_WIDTH
    grid_depth = board.rows * CELL_DEPTH
    background = BACKGROUNDS[kind]
    description = (
        f"{number(width)} x {number(depth)} mm artwork; {board.columns} x {board.rows} grid "
        f"of {number(grid_width)} x {number(grid_depth)} mm. Squares {number(CELL_WIDTH)} mm wide "
        f"and {number(CELL_DEPTH)} mm deep, the standard 317 x 348 mm grid of a 9 x 9 board. "
        f"Front and back grid lines {THICK_LINE} mm, other lines {THIN_LINE} mm. "
        f"Lines and lettering 100% black (#000000); {background}. Lettering is Yuji Syuku, "
        f"converted to outlines. Print at 100% scale. Made by make_artwork.py from "
        f"{MASTER.name}."
    )
    parts = [
        "<?xml version='1.0' encoding='UTF-8'?>",
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{number(width)}mm" '
        f'height="{number(depth)}mm" viewBox="0 0 {number(width)} {number(depth)}">',
        f"<title>{board.title}, {kind}</title><desc>{description}</desc>",
    ]
    if kind == "wood":
        parts += wood(width, depth)
    elif kind == "solid":
        parts.append(
            f'<rect id="background" x="0" y="0" width="{number(width)}" '
            f'height="{number(depth)}" fill="{hex_color(WOOD_BASE)}"/>'
        )
    parts += grid(board)
    parts += lettering(board, glyphs)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def set_png_dpi(path: Path, dpi: int) -> None:
    """Writes the resolution into a PNG (its pHYs chunk).

    Without it, print software reads the PNG as 72 dpi and prints it about
    four times too large.
    """
    data = path.read_bytes()
    signature, rest = data[:8], data[8:]
    chunks = []
    while rest:
        (length,) = struct.unpack(">I", rest[:4])
        kind = rest[4:8]
        chunks.append((kind, rest[: 12 + length]))
        rest = rest[12 + length :]
    per_metre = round(dpi / 0.0254)
    body = struct.pack(">IIB", per_metre, per_metre, 1)
    phys = struct.pack(">I", len(body)) + b"pHYs" + body
    phys += struct.pack(">I", zlib.crc32(b"pHYs" + body) & 0xFFFFFFFF)
    output = [signature]
    for kind, chunk in chunks:
        if kind == b"pHYs":
            continue
        output.append(chunk)
        if kind == b"IHDR":
            output.append(phys)
    path.write_bytes(b"".join(output))


def render(svg: Path, png: bool, pdf: bool) -> None:
    """Writes the PNG and PDF of one SVG with rsvg-convert."""
    converter = shutil.which("rsvg-convert")
    if converter is None:
        sys.exit("--png and --pdf need rsvg-convert (from librsvg)")
    if png:
        target = svg.with_name(f"{svg.stem}-{DPI}dpi.png")
        subprocess.run(
            [converter, "-d", str(DPI), "-p", str(DPI), "-f", "png", "-o", str(target), str(svg)],
            check=True,
        )
        set_png_dpi(target, DPI)
        print("wrote", target.name)
    if pdf:
        target = svg.with_suffix(".pdf")
        subprocess.run([converter, "-f", "pdf", "-o", str(target), str(svg)], check=True)
        print("wrote", target.name)


def main() -> None:
    """Writes the boards, and with --png and --pdf, their images."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--png", action="store_true", help=f"also write {DPI} dpi PNGs")
    parser.add_argument("--pdf", action="store_true", help="also write PDFs")
    args = parser.parse_args()

    glyphs = read_master()
    outputs = [MASTER]
    boards = [(MINISHOGI, "transparent")]
    boards += [(board, kind) for kind in ("wood", "solid") for board in (SHOGI, MINISHOGI)]
    for board, kind in boards:
        target = HERE / f"{board.name}-{kind}.svg"
        target.write_text(document(board, glyphs, kind), encoding="utf-8")
        print("wrote", target.name)
        outputs.append(target)
    if args.png or args.pdf:
        for svg in outputs:
            render(svg, args.png, args.pdf)


if __name__ == "__main__":
    main()
