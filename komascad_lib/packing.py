"""Packs flat pieces onto print beds by their real outlines.

A koma lies face down as a pentagon: wide at the base, narrower at the
shoulders, with a point. Packing by bounding boxes wastes the space beside
the slanted sides. Here each row alternates the pieces point back and point
forward (a turn of 180 degrees about the vertical), so the slanted sides of
neighbors run side by side, and each row moves as far back as the row
behind it allows. Distances are measured between the real outlines.

The layout also leaves what the printer needs:
  - a margin at each bed edge, for the skirt and the first-layer edge;
  - an empty back-right corner for the prime tower of a multi-color print.

All lengths are in mm. The bed origin is its front-left corner, x to the
right, y to the back.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import NamedTuple

Point = tuple[float, float]
Polygon = list[Point]  # convex, counterclockwise

# The closest that two pieces come to each other. The outlines are exact, so
# this holds everywhere along the slanted sides, not only at the corners.
PIECE_GAP = 4.0

# Kept empty along each bed edge: room for the skirt (the face-down profile
# prints 6 loops) and away from the plate edge, where the first layer is weakest.
EDGE_MARGIN = 6.0

# The empty corner at the back right for the prime tower, (width, depth).
# Bambu Studio's tower is 35 mm wide; its depth grows with the flush volume.
PRIME_TOWER = (40.0, 40.0)

# Binary searches stop when the interval is this small.
SEARCH_TOLERANCE = 0.01

TURNS = (0, 180)  # degrees about the vertical axis


class Placement(NamedTuple):
    """Where one piece goes.

    Attributes:
        plate: The plate, from 0.
        x: The x of the middle of the piece's footprint box, from the bed's front-left corner.
        y: The y of the middle of the piece's footprint box.
        turn: 0 or 180 degrees about the vertical axis, about the middle of the box.
    """

    plate: int
    x: float
    y: float
    turn: int


# --- Geometry ---------------------------------------------------------------------


def convex_hull(points: Sequence[Point]) -> Polygon:
    """The convex outline of a set of points, counterclockwise (monotone chain)."""
    unique = sorted(set(points))
    if len(unique) < 3:
        return list(unique)

    def cross(o: Point, a: Point, b: Point) -> float:
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower: Polygon = []
    for point in unique:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper: Polygon = []
    for point in reversed(unique):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def centered_outline(points: Sequence[Point], turn: int) -> Polygon:
    """The convex outline, moved so that its box is centered on the origin, then turned.

    Args:
        points: The footprint points of a piece.
        turn: 0 or 180 degrees.
    """
    hull = convex_hull(points)
    xs = [x for x, _ in hull]
    ys = [y for _, y in hull]
    middle_x = (min(xs) + max(xs)) / 2
    middle_y = (min(ys) + max(ys)) / 2
    centered = [(x - middle_x, y - middle_y) for x, y in hull]
    if turn == 180:
        centered = [(-x, -y) for x, y in centered]
    return centered


def _box(polygon: Polygon) -> tuple[float, float, float, float]:
    xs = [x for x, _ in polygon]
    ys = [y for _, y in polygon]
    return min(xs), max(xs), min(ys), max(ys)


def _moved(polygon: Polygon, dx: float, dy: float) -> Polygon:
    return [(x + dx, y + dy) for x, y in polygon]


def _overlap(a: Polygon, b: Polygon) -> bool:
    """True when two convex polygons overlap (separating axis test)."""
    for polygon in (a, b):
        for index, (x1, y1) in enumerate(polygon):
            x2, y2 = polygon[(index + 1) % len(polygon)]
            normal = (y1 - y2, x2 - x1)
            a_values = [normal[0] * x + normal[1] * y for x, y in a]
            b_values = [normal[0] * x + normal[1] * y for x, y in b]
            if max(a_values) < min(b_values) or max(b_values) < min(a_values):
                return False
    return True


def _point_segment(p: Point, a: Point, b: Point) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = dx * dx + dy * dy
    t = (
        0.0
        if length == 0
        else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length))
    )
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def distance(a: Polygon, b: Polygon) -> float:
    """The shortest distance between two convex polygons; 0 when they overlap."""
    if _overlap(a, b):
        return 0.0
    best = math.inf
    for first, second in ((a, b), (b, a)):
        for point in first:
            for index, start in enumerate(second):
                end = second[(index + 1) % len(second)]
                best = min(best, _point_segment(point, start, end))
    return best


def _clear_shift(fixed: Polygon, moving: Polygon, axis: int, sign: int, gap: float) -> float:
    """How far to move one polygon along an axis to stand gap away from another.

    The distance between two convex shapes is a convex function of a straight
    move, so the smallest clear move is found by bisection.

    Args:
        fixed: The polygon that stays.
        moving: The polygon that moves.
        axis: 0 to move along x, 1 along y.
        sign: +1 to move in the positive direction, -1 in the negative.
        gap: The distance to keep.

    Returns:
        The move, at least 0, in the given direction.
    """

    def clear(shift: float) -> bool:
        dx, dy = (sign * shift, 0.0) if axis == 0 else (0.0, sign * shift)
        return distance(fixed, _moved(moving, dx, dy)) >= gap

    if clear(0.0):
        return 0.0
    fixed_box = _box(fixed)
    moving_box = _box(moving)
    # Far enough that the boxes stand gap apart: always clear.
    if sign > 0:
        high = fixed_box[2 * axis + 1] - moving_box[2 * axis] + gap
    else:
        high = moving_box[2 * axis + 1] - fixed_box[2 * axis] + gap
    low = 0.0
    while high - low > SEARCH_TOLERANCE:
        middle = (low + high) / 2
        if clear(middle):
            high = middle
        else:
            low = middle
    return high


# --- Rows -------------------------------------------------------------------------


class _Row(NamedTuple):
    pieces: list[tuple[int, int, Polygon]]  # (piece index, turn, outline at its place)


def _build_row(
    outlines: dict[tuple[int, int], Polygon],
    queue: list[int],
    left: float,
    right: float,
    first_turn: int,
    gap: float,
) -> _Row:
    """Fills one row from the left, alternating the turn of the pieces.

    The row is built with its back edge at y = 0. Each piece moves left until
    it stands gap away from the pieces before it.
    """
    placed: list[tuple[int, int, Polygon]] = []
    turn = first_turn
    for index in queue:
        outline = outlines[(index, turn)]
        min_x, max_x, _, max_y = _box(outline)
        # Start against the left edge, back edge at y = 0.
        candidate = _moved(outline, left - min_x, -max_y)
        shift = 0.0
        for _, _, other in placed:
            shift = max(
                shift, _clear_shift(other, _moved(candidate, shift, 0.0), 0, 1, gap) + shift
            )
        candidate = _moved(candidate, shift, 0.0)
        if _box(candidate)[1] > right:
            break
        placed.append((index, turn, candidate))
        turn = 180 - turn
    return _Row(placed)


def _drop_row(row: _Row, top: float, obstacles: list[Polygon], gap: float) -> float:
    """How far forward a row built at y = 0 must move to stand gap from the obstacles.

    Returns:
        The y shift (0 or less) that puts the row as far back as it can go
        without passing top.
    """
    shift = top  # the row's back edge starts at the top limit
    for _, _, outline in row.pieces:
        moved = _moved(outline, 0.0, shift)
        min_x, max_x, _, _ = _box(moved)
        for obstacle in obstacles:
            o_min_x, o_max_x, _, _ = _box(obstacle)
            if o_max_x + gap <= min_x or max_x + gap <= o_min_x:
                continue
            shift -= _clear_shift(obstacle, _moved(outline, 0.0, shift), 1, -1, gap)
    # A later drop can bring the row near an obstacle already passed: check again.
    for _, _, outline in row.pieces:
        moved = _moved(outline, 0.0, shift)
        for obstacle in obstacles:
            if distance(obstacle, moved) < gap - SEARCH_TOLERANCE:
                return _drop_row(row, shift, obstacles, gap)
    return shift


# --- Plates -----------------------------------------------------------------------


def pack(
    footprints: Sequence[Sequence[Point]],
    bed: tuple[float, float],
    gap: float = PIECE_GAP,
    edge: float = EDGE_MARGIN,
    prime_tower: tuple[float, float] | None = PRIME_TOWER,
) -> list[Placement]:
    """Spreads pieces over as few plates as they need.

    Pieces keep their order: rows fill from the back of the bed, each from the
    left, so the pieces of one kind stay together. Each row alternates point
    back and point forward. The pieces of each plate are centered on the free
    part of the bed.

    Args:
        footprints: The footprint points (x, y) of each piece, as it lies on the bed.
        bed: The width and depth of the print bed.
        gap: The closest that two pieces may come.
        edge: The margin kept at each bed edge.
        prime_tower: The (width, depth) of the corner kept empty at the back
            right, or None to keep none.

    Returns:
        The placement of each piece, in the order given.

    Raises:
        ValueError: A piece does not fit the bed.
    """
    width, depth = bed
    left, right, front, back = edge, width - edge, edge, depth - edge
    outlines = {
        (index, turn): centered_outline(points, turn)
        for index, points in enumerate(footprints)
        for turn in TURNS
    }
    for index in range(len(footprints)):
        min_x, max_x, min_y, max_y = _box(outlines[(index, 0)])
        if max_x - min_x > right - left or max_y - min_y > back - front:
            raise ValueError(
                f"A piece of {max_x - min_x:.1f} x {max_y - min_y:.1f} mm does not fit "
                f"a {width:g} x {depth:g} mm bed with {edge:g} mm edges"
            )

    tower: Polygon | None = None
    if prime_tower:
        tower_width, tower_depth = prime_tower
        tower = [
            (right - tower_width, back - tower_depth),
            (right, back - tower_depth),
            (right, back),
            (right - tower_width, back),
        ]

    placements: list[Placement | None] = [None] * len(footprints)
    queue = list(range(len(footprints)))
    plate = 0
    while queue:
        rows: list[_Row] = []
        obstacles: list[Polygon] = [tower] if tower else []
        top = back
        while queue:
            row, shift = _next_row(outlines, queue, left, right, top, obstacles, tower, gap)
            if not row.pieces or _row_front(row, shift) < front:
                break
            placed_row = _Row([(i, t, _moved(o, 0.0, shift)) for i, t, o in row.pieces])
            rows.append(placed_row)
            obstacles += [outline for _, _, outline in placed_row.pieces]
            queue = queue[len(row.pieces) :]
            top = max(_box(o)[3] for _, _, o in placed_row.pieces)  # rows may nest
            top = min(top, back)
        if not rows:
            raise ValueError("A piece does not fit the free part of the bed")
        _center(rows, tower, left, right, front, back, gap)
        for placed_row in rows:
            for index, turn, outline in placed_row.pieces:
                min_x, max_x, min_y, max_y = _box(outline)
                placements[index] = Placement(plate, (min_x + max_x) / 2, (min_y + max_y) / 2, turn)
        plate += 1
    return [placement for placement in placements if placement is not None]


def _row_front(row: _Row, shift: float) -> float:
    return min(_box(outline)[2] for _, _, outline in row.pieces) + shift


def _next_row(
    outlines: dict[tuple[int, int], Polygon],
    queue: list[int],
    left: float,
    right: float,
    top: float,
    obstacles: list[Polygon],
    tower: Polygon | None,
    gap: float,
) -> tuple[_Row, float]:
    """Builds the next row and finds how far back it can go.

    Both turns of the first piece are tried, and, beside the prime tower, a
    row that stops short of the tower as well as one that passes under it.
    The row that places the most pieces for the bed depth that it uses wins.
    """
    limits = [right]
    if tower:
        limits.append(_box(tower)[0] - gap)
    best: tuple[_Row, float] | None = None
    best_key = (0.0, 0.0)
    for limit in limits:
        for first_turn in TURNS:
            row = _build_row(outlines, queue, left, limit, first_turn, gap)
            if not row.pieces:
                continue
            shift = _drop_row(row, top, obstacles, gap)
            used = top - _row_front(row, shift)
            key = (len(row.pieces) / used, shift)
            if best is None or key > best_key:
                best, best_key = (row, shift), key
    if best is None:
        return _Row([]), 0.0
    return best


def _clear_part(
    outlines: list[Polygon], others: list[Polygon], dx: float, dy: float, gap: float
) -> float:
    """The largest part of a move (0 to 1) that keeps outlines gap away from others.

    Args:
        outlines: The outlines that move.
        others: The outlines and areas to keep clear of.
        dx: The x of the full move.
        dy: The y of the full move.
        gap: The distance to keep.
    """

    def clear(part: float) -> bool:
        return all(
            distance(other, _moved(outline, part * dx, part * dy)) >= gap - SEARCH_TOLERANCE
            for outline in outlines
            for other in others
        )

    if clear(1.0):
        return 1.0
    low, high = 0.0, 1.0
    while high - low > SEARCH_TOLERANCE:
        middle = (low + high) / 2
        if clear(middle):
            low = middle
        else:
            high = middle
    return low


def _shift_row(row: _Row, dx: float, dy: float) -> _Row:
    return _Row([(index, turn, _moved(outline, dx, dy)) for index, turn, outline in row.pieces])


def _center(
    rows: list[_Row],
    tower: Polygon | None,
    left: float,
    right: float,
    front: float,
    back: float,
    gap: float,
) -> None:
    """Moves the pieces of a plate toward the middle of the bed, as far as the tower allows.

    The whole plate moves first; then each row moves across on its own, as far
    as its neighbors allow, so that a short row sits in the middle too.
    """
    tower_list = [tower] if tower else []
    outlines = [outline for row in rows for _, _, outline in row.pieces]
    min_x, max_x, min_y, max_y = _box([point for outline in outlines for point in outline])
    dx = (left + right) / 2 - (min_x + max_x) / 2
    dy = (front + back) / 2 - (min_y + max_y) / 2
    part = _clear_part(outlines, tower_list, dx, dy, gap)
    rows[:] = [_shift_row(row, part * dx, part * dy) for row in rows]

    for row_index, row in enumerate(rows):
        row_outlines = [outline for _, _, outline in row.pieces]
        others = [o for i, r in enumerate(rows) if i != row_index for _, _, o in r.pieces]
        row_min, row_max, _, _ = _box([point for outline in row_outlines for point in outline])
        dx = (left + right) / 2 - (row_min + row_max) / 2
        part = _clear_part(row_outlines, others + tower_list, dx, 0.0, gap)
        rows[row_index] = _shift_row(row, part * dx, 0.0)
