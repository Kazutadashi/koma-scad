"""Packing pieces onto print beds by their outlines."""

import math
import unittest

from komascad_lib import packing

# A face-down shogi pawn, as KomaSCAD renders it: base at the front, point at the back.
PAWN = [
    (-12.25, -0.76),
    (12.25, -0.76),
    (12.25, 0.0),
    (8.24, 24.94),
    (0.0, 27.58),
    (-8.24, 24.94),
    (-12.25, 0.0),
]


def placed_outlines(footprints, placements):
    """The outline of each piece where it was placed, with its plate."""
    result = []
    for points, placement in zip(footprints, placements, strict=True):
        outline = packing.centered_outline(points, placement.turn)
        result.append((placement.plate, [(x + placement.x, y + placement.y) for x, y in outline]))
    return result


class PackingTests(unittest.TestCase):
    """Pieces keep their gap, stay on the bed and leave the tower corner empty."""

    def test_pieces_keep_the_gap_and_the_edges(self):
        footprints = [PAWN] * 60
        bed = (256.0, 256.0)
        placements = packing.pack(footprints, bed)
        outlines = placed_outlines(footprints, placements)
        for index, (plate, outline) in enumerate(outlines):
            for x, y in outline:
                self.assertGreaterEqual(x, packing.EDGE_MARGIN - 1e-6)
                self.assertLessEqual(x, bed[0] - packing.EDGE_MARGIN + 1e-6)
                self.assertGreaterEqual(y, packing.EDGE_MARGIN - 1e-6)
                self.assertLessEqual(y, bed[1] - packing.EDGE_MARGIN + 1e-6)
            for other_plate, other in outlines[index + 1 :]:
                if other_plate == plate:
                    gap = packing.distance(outline, other)
                    self.assertGreaterEqual(gap, packing.PIECE_GAP - 0.02)

    def test_the_prime_tower_corner_stays_empty(self):
        bed = (256.0, 256.0)
        width, depth = packing.PRIME_TOWER
        edge = packing.EDGE_MARGIN
        tower = [
            (bed[0] - edge - width, bed[1] - edge - depth),
            (bed[0] - edge, bed[1] - edge - depth),
            (bed[0] - edge, bed[1] - edge),
            (bed[0] - edge - width, bed[1] - edge),
        ]
        footprints = [PAWN] * 60
        for _, outline in placed_outlines(footprints, packing.pack(footprints, bed)):
            self.assertGreaterEqual(packing.distance(tower, outline), packing.PIECE_GAP - 0.02)

    def test_neighbors_alternate_and_nest(self):
        """Turned neighbors fit more pieces on a plate than a grid of boxes."""
        placements = packing.pack([PAWN] * 200, (256.0, 256.0), prime_tower=None)
        on_first = [placement for placement in placements if placement.plate == 0]
        self.assertEqual({placement.turn for placement in on_first}, {0, 180})
        box_width, box_depth = 24.5, 28.34
        usable = 256.0 - 2 * packing.EDGE_MARGIN + packing.PIECE_GAP
        grid = math.floor(usable / (box_width + packing.PIECE_GAP)) * math.floor(
            usable / (box_depth + packing.PIECE_GAP)
        )
        self.assertGreater(len(on_first), grid)

    def test_overflow_goes_to_more_plates_in_order(self):
        placements = packing.pack([PAWN] * 60, (180.0, 180.0))
        plates = [placement.plate for placement in placements]
        self.assertGreater(max(plates), 0)
        self.assertEqual(plates, sorted(plates))

    def test_a_piece_larger_than_the_bed_is_refused(self):
        with self.assertRaises(ValueError):
            packing.pack([PAWN], (20.0, 20.0))


if __name__ == "__main__":
    unittest.main()
