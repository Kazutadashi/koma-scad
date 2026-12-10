# Printed board artwork

Flat artwork of the board (盤) for printing on film, cloth or wood, such as by
a DTF (direct-to-film) print shop. The 3D-printed board in [`ban/`](../../ban)
uses the same squares.

## Files

| Board | Background | Size (mm) | Files |
| --- | --- | --- | --- |
| Shogi, 9 × 9 | Transparent | 343 × 374 | `shogi-9x9-transparent.svg`, `.pdf`, `-300dpi.png` |
| Shogi, 9 × 9 | Wood | 343 × 374 | `shogi-9x9-wood.svg`, `.pdf`, `-300dpi.png` |
| Minishogi, 5 × 5 | Transparent | 202.1 × 219.3 | `minishogi-5x5-transparent.svg`, `.pdf`, `-300dpi.png` |
| Minishogi, 5 × 5 | Wood | 202.1 × 219.3 | `minishogi-5x5-wood.svg`, `.pdf`, `-300dpi.png` |
| Shogi, 9 × 9 | Solid | 343 × 374 | `shogi-9x9-solid.svg`, `.pdf`, `-300dpi.png` |
| Minishogi, 5 × 5 | Solid | 202.1 × 219.3 | `minishogi-5x5-solid.svg`, `.pdf`, `-300dpi.png` |

On the transparent boards, only the lines and lettering print: everything
else is clear. On the wood boards, a printed wood grain covers the whole
artwork. The solid boards have the wood's base color, #F2DEAA, with no grain.

## Sizes

The Japan Shogi Association sets no rule for the size of a board. The sizes
here are the reference sizes it published for a standard board:

| | Size |
| --- | --- |
| Board | 1尺1寸 × 1尺2寸, 333 × 364 mm |
| 9 × 9 grid | 317 × 348 mm |
| One square | 35.22 × 38.67 mm (317 / 9 × 348 / 9) |

The squares are always this size, on the minishogi board too. Outside the
grid, a 13 mm border holds the coordinates, so the artwork is 10 mm larger
than a board in each direction.

| Detail | Value |
| --- | --- |
| Grid lines | 0.42 mm; the front and back edges of the grid 0.84 mm |
| Star points (9 × 9 only) | 2.1 mm across, on the corners of the middle 3 × 3 squares |
| Files (columns) | 9 to 1 (5 to 1 on minishogi) from left to right, below the grid and turned above it |
| Ranks (rows) | 一 to 九 (一 to 五) from the back, on the left and turned on the right |
| Lettering | Yuji Syuku, converted to outlines: no font is needed to print it |
| Black | 100% black, #000000 |

## Sending a board to a print shop

- Send the PDF or the SVG: both hold the exact size. Ask for 100% scale.
- The PNG is 300 dpi. It is one pixel wider than the exact size, so use it
  only when the shop asks for an image.
- Transparent boards: the clear parts get no ink. Ask the shop whether a white
  underbase goes under the black; on a light surface it is not needed.
- Wood and solid boards: the color runs to the edge with no bleed. If the
  shop trims after printing and asks for bleed, tell them so before they
  print.
- Check one test print with a ruler: one square is 35.2 mm wide and 38.7 mm
  deep.

## Making the files

`shogi-9x9-transparent.svg` is the master. Every other file is made from it by
[`make_artwork.py`](make_artwork.py), so the squares, lines and lettering stay
the same on every board:

```bash
python3 artwork/ban/make_artwork.py --png --pdf
```

The PNG and PDF need `rsvg-convert` (from librsvg). The wood grain is drawn
from a fixed seed, so each run makes the same files. To change the wood, edit
`WOOD_SEED` or the `WOOD_` colors in the script. To change the look of the
board, edit the master and run the script again.
