# Command reference

`komascad.py` is the command-line tool. It needs Python 3.10 or later (on
Windows, type `py` instead of `python3`). `preview`, `check`, `export` and
`ban` also need OpenSCAD. The tool uses, in this order: the program given with
`--openscad PATH`, the `OPENSCAD` environment variable, `openscad` on your
PATH, then the default install folder (`C:\Program Files\OpenSCAD\` on
Windows, **Applications** on macOS). See [install](install.md).

```bash
python3 komascad.py COMMAND [options]
```

| Command | Use it to |
| --- | --- |
| [`list [GAME]`](#list) | Show the games, or the pieces in one game |
| [`build`](#build) | Make the game presets after you edit `koma/presets/pieces/` |
| [`preview GAME`](#preview) | Show every piece of a game on one HTML page |
| [`check GAME [PIECE ...]`](#check) | Check that the lettering will print |
| [`export GAME [PIECE ...]`](#export) | Write color 3MF files |
| [`set FILE NAME=VALUE ...`](#set) | Change a setting in many presets of a hand-kept file |
| [`ban [BOARD]`](#ban) | Show the board presets, or write the color 3MF files of one board |

`python3 komascad.py COMMAND --help` shows the options of one command.

## Terms

- **GAME** is a game name from `list`, such as `shogi`. It can also be the
  path of a preset file, such as `koma/koma.json` or
  `koma/presets/misc/taikyoku.json`.
- **PIECE** is a preset name, or part of one, in any letter case. `pawn`
  selects `Shogi 09 - Pawn`. `king` selects both kings. Put quotes around
  text with spaces.
- **`-o DIR`** sets the output folder.
- **`-n`** shows what the command would do. It writes nothing. For
  `export`, it also marks each file that exists and will be skipped, and
  shows the print orientation.
- **`-f`** writes files that the command would otherwise keep.
- The exit status is 0 when the command works, 1 when it fails, and 2 for a
  wrong command line.

## list

```bash
python3 komascad.py list                               # all games
python3 komascad.py list shogi                         # the pieces in shogi, and how many
python3 komascad.py list -l koma/presets/misc/taikyoku.json # also show each Category
```

## build

```bash
python3 komascad.py build
```

Makes `koma/presets/games/*.json` and `koma/koma.json` from `koma/presets/pieces/`
and `koma/presets/games.json`. Run it after you edit these files. It also writes
the [print test page](print/print-test-page.md) files in `koma/presets/print-test/`.

`preview`, `check` and `export` do not use a game file that is older than
its piece files. They tell you to build first.

| Option | Effect |
| --- | --- |
| `--check` | Show the generated files that are old. Write nothing. Exit with 1 if a file is old. |
| `-f`, `--force` | Write `koma/koma.json` even if it has Customizer changes |

The build stops if `koma/koma.json` has Customizer changes that are not in
the piece files. It shows each change. See
[tune a piece by eye](user-guide.md#tune-a-piece-by-eye-in-openscad).

## preview

```bash
python3 komascad.py preview minishogi
```

Renders the front and back of every piece at one scale. It writes
`exports/preview/minishogi/index.html`. Open it in a browser. `-o DIR` sets
another folder.

## check

```bash
python3 komascad.py check shogi
python3 komascad.py check koma/presets/misc/chu-shogi-learner.json
```

Measures the lettering of each face at **Print Line Width**. It shows the
share of strokes thinner than one printed line, and of gaps narrower than one
line. A piece above 2.5% or 5% shows FAIL, and the exit status is 1. See
[lettering printability](parameters.md#lettering-printability).

## export

```bash
python3 komascad.py export shogi
```

Writes one color 3MF for each different piece into `exports/shogi/`. Add
options to change this:

| To get | Add |
| --- | --- |
| The full set in one 3MF | `--per-file all` |
| The full set in files of at most 20 pieces | `--per-file 20` |
| Some pieces only | Their names: `export shogi pawn king` |
| Another output folder | `-o DIR` |
| Pieces flat on the front face | `--orientation front-down` |
| Pieces flat on the back face | `--orientation back-down` |
| Pieces standing on the heel | `--orientation upright` |
| Several pieces rendered at the same time | `-j N` |
| A list of the files and their orientation, without rendering | `-n` |
| New files after a change | `-f` |
| Lettering that the check stops | `--no-print-check` |
| Files without filament slots | `--plain` |
| Another name on layout files | `--name "My Shogi"` |
| Layouts for another bed size | `--bed 220x220` |
| No empty corner for the prime tower | `--prime-tower none` |

Before it renders, `export` runs the same test as `check`. It stops if a piece
fails.

### One file for each piece, or full sets

Without `--per-file`, the tool exports each different piece one time.
`manifest.json` in the output folder gives how many of each a set needs.

With `--per-file`, the tool renders each piece one time and places it as many
times as the set needs. `--per-file all` puts the full set in one file. A
number puts at most that many pieces in each file.

### How a layout is packed

The tool packs the pieces of a layout by their real outlines, not by boxes
around them:

- In each row, every other piece is turned half a turn, point to the front.
  The slanted sides of neighbors then run side by side, and each row moves
  back into the gaps of the row behind it.
- Pieces stand 4 mm apart at their closest point.
- A 6 mm margin stays empty along each bed edge, for the skirt.
- A 40 × 40 mm corner at the back right stays empty for the prime tower.
  In the slicer, drag the prime tower into it. For a print with one filament,
  add `--prime-tower none`. Another size: `--prime-tower 35x50`.
- When the pieces do not fit on one plate of the bed, the file gets more
  plates. Set the bed with `--bed` (default `256x256`).

A full flat shogi set fits one plate of a 220 × 220 mm bed, and two plates
of a 180 × 180 mm bed. A 256 × 256 mm plate holds 68 flat pawns.

The counts come from `pieceCounts` in the preset file. A preset that is not
in `pieceCounts` counts once.

A preset file can also have `layoutRows`: the number of pieces in each row,
from the back of the bed. Each row is then only as deep as its own pieces.
The numbers must add up to all the pieces in the file. The tool uses
`layoutRows` only when one file holds all the pieces, and a row plan
replaces the packing above. The print test page uses it:

```json
"layoutRows": [5, 5, 10, 11]
```

Or it can have `layoutPositions`: the [x, y] of the middle of each piece, in
mm from the middle of the bed. The pieces go in file order, each preset
repeated as `pieceCounts` gives. Positions replace `layoutRows`. The
[bed consistency test](print/print-test-page.md#bed-consistency-test) uses them to
put pieces in the corners of the bed:

```json
"layoutPositions": [[-103.75, 102], [73.25, 102], [-15.25, 0]]
```

Do not let the slicer arrange the plate: arranging moves the pieces.

### Print orientation

`--orientation` sets the orientation of all pieces. Without it, each piece
uses its saved **Print Orientation**. The bundled sets lie front face down,
the way we print them; the [print guide](print/print-guide.md#why-face-down)
tells you why. A new preset made from the model's own defaults stands
upright, so add `--orientation front-down` for your own pieces.
`export -n` shows the orientation that the export will use.
Raised text cannot be on the face that touches the bed: the export stops.

### Render faster

`-j N` renders N different pieces at the same time. Each OpenSCAD run uses
one processor core and can use 1 GB of memory or more. Select N for your
computer:

```bash
python3 komascad.py export shogi --per-file all -j 4
```

### Stop and continue

The tool does not write a file that exists. Stop an export, then run the same
command again: it continues with the remaining files. A file is complete when
it has its `.3mf` name. Use `-f` after a change, to write the files again.

When you export a full game or preset file, `manifest.json` lists the files,
their sizes and their checksums.

### Filament slots

Each 3MF holds the standard 3MF colors. It also holds the filament slot of
each part. Bambu Studio (tested) and Elegoo Slicer read the slots;
OrcaSlicer is expected to, but is not tested yet. See
[the print guide](print/print-guide.md#import-a-color-3mf). Use `--plain`
to leave the slots out, for a tool that cannot read them. Bambu Studio's
command line is one such tool.

### Change text or colors on export

Change the text and colors of the exported pieces without a change to the
preset:

```bash
python3 komascad.py export shogi "King (Osho)" --body-color Purple --front-color Silver --signature-text "KomaSCAD"
```

The options are `--front-text`, `--back-text`, `--body-color`,
`--front-color`, `--back-color`, `--signature-text` and `--signature-color`.
They change every exported piece, so name the piece. `--signature-text` also
turns the signature on.

### Your own presets

The Customizer saves your presets in `koma/koma.json`. Export one by name:

```bash
python3 komascad.py export koma/koma.json "My piece"
```

Any Customizer preset file works the same way. To see the names saved in a
file, run `python3 komascad.py list koma/koma.json`. `--openscad PATH` uses a
specific OpenSCAD program.

## set

```bash
python3 komascad.py set my-presets.json Base_Width=30 --category "grid search"
```

Sets the same value in a group of presets in a file that you keep by hand,
such as a file in `koma/presets/misc/`. Give one or more `NAME=VALUE` pairs. Then
select the presets:

| Option | Selects |
| --- | --- |
| `--preset TEXT` | Presets with TEXT in their name. You can use it more than once. |
| `--category TEXT` | Presets with TEXT in their Category. You can use it more than once. |
| `--all` | All presets in the file |

Use the exact parameter names. Put quotes around a pair with brackets, commas
or spaces:

```bash
python3 komascad.py set my-presets.json 'Front_Glyph_Width=[1.0, 1.1, 1.0]' --preset 'Grid 05'
```

The command shows each change. Add `-n` to see the changes without a change to
the file. A parameter that a preset does not have stops the command: it is
usually a spelling mistake.

Do not use `set` on the generated game files. The next build overwrites
them. Edit `koma/presets/pieces/` instead.

## ban

```bash
python3 komascad.py ban                                # the boards in ban/ban.json
python3 komascad.py ban "Shogi - 2 x 2 panels"         # one board
python3 komascad.py ban "Minishogi - 2 x 2" -n         # show the files; render nothing
python3 komascad.py ban "My board" -p my-boards.json   # a board from another preset file
```

Without **BOARD**, the command shows each board preset with its squares and
panels. **BOARD** is a preset name, or part of one, in any letter case. It
must select one board.

The command reads the saved preset. Save your changes in the Customizer
before you export. The files go to `exports/ban/BOARD/`:

- A one-piece board is one file, `BOARD.3mf`.
- A board in panels has `BOARD - Whole board.3mf`: every panel, and every
  connector or key, on as many plates as the print bed (**Print Bed Width**
  and **Print Bed Depth**) needs. It also has one file for each panel,
  `BOARD - Panel CC-RR.3mf`. `CC-RR` is the column and row of the panel, from
  0 at the front left.
- A board with **Joint Style** Connectors or Keys also has
  `BOARD - Connectors.3mf` or `BOARD - Keys.3mf`, with all of them and the
  spares.
- `manifest.json` gives the assembly order, and the size, offset and
  neighbors of each panel. It also lists the files and every setting.

| Option | Effect |
| --- | --- |
| `-p`, `--presets FILE` | Read the boards from FILE instead of `ban/ban.json` |
| `-o`, `--output DIR` | Write the files to DIR |
| `-f`, `--force` | Write files that exist again |
| `--plain` | Leave out the filament slots (see [Filament slots](#filament-slots)) |
| `-n`, `--dry-run` | Show the files. Read the board, but render nothing |
| `--openscad PATH` | Use a specific OpenSCAD program |

Each panel has two parts: **Body** on filament 1, and **Markings** on
filament 2. Existing files are skipped, as with `export`. The
[board guide](ban.md#export-a-color-3mf) tells you how to print them.
