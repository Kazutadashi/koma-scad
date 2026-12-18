# Komabako: the piece box

`komabako/komabako.scad` makes a komabako: a box with a lid for a set of
pieces. The defaults hold the 40 pieces of a shogi set, loose.

## Make a komabako

1. Open `komabako/komabako.scad` in OpenSCAD ([install it](install.md) first).
2. In **02 - Pieces**, set the number of pieces and the size of the largest
   piece.
3. Set **Output Mode** to **Closed**. Press F5 to see the box with its lid.
4. Read the outside and inside sizes in the Console.
5. Set **Output Mode** to **Box and lid**, or to **Box** and **Lid** in turn.
6. Press F6. Export the STL.

Closed works with F5 only.

## Lid styles

| Lid Style | Shape |
| --- | --- |
| Inro (default) | The lid sits on a step at the top of the box. Its sides are flush with the box, so the closed box reads as one block with a fine line around it (印籠). |
| Cap | The lid fits over the outside of the box. |

An Inro lid takes part of the box wall for its step. Keep
**Wall Thickness** at least **Lid Skirt Thickness** + **Lid Clearance** +
1.2 mm.

## Size

With **Inner Width**, **Inner Depth** and **Inner Height** at 0, the inside
follows the pieces:

- The floor is 3.3 times the width of the largest piece, or 3 times its
  length, whichever is larger.
- The pieces lie in layers of **Pieces Per Layer**. Each layer adds
  **Packing Factor** times the piece thickness. Loose pieces nest, so the
  factor is less than 1.
- **Headroom** adds space above the top layer.

For 40 pieces of the bundled shogi set, the inside is 96 x 96 x 34.8 mm, and
the closed box is 104 x 104 x 41.3 mm. Set an inside size to make the box fit
a packing of your choice.

## Print

- The box prints on its bottom, and the lid prints top down. Neither needs
  supports.
- The outside edges have a 45 degree chamfer (面取り), and the corners are
  rounded (隅丸).
- **Kuwa** is the color of the island mulberry of fine boxes. **Kurogaki**
  is the color of black persimmon. Use a matte PLA.
- Print the lid first. Raise **Lid Clearance** if it is tight.

A fine box holds the pieces in a cloth bag (駒袋), so that they do not knock
together. A PLA box cannot include one.

## Lid label

**Label Text** is cut into the lid top, one character under the other, as on
the paper label (題箋) of a wooden komabako. The characters run along the
long side of the lid and read from top to bottom. **Label Frame** draws a
double line around them.

With **Label Size** at 0, the characters are as large as the label allows.
The model stops if they would be smaller than **Label Min Text Size**. The
frame lines are 1 mm, two first-layer lines, with a 2 mm gap.

The lid label and a maker's mark on the lid top cannot both be used. Put the
mark on the underside.

## Filled engravings

Set **Inlay Filament**, such as Black, to fill the mark and the lid label
with a second filament, flush with the surface. Export **Box inlay** and
**Lid inlay** as well as **Box** and **Lid**, and load each inlay into the
slicer as a part of its box or lid, in the second filament.

The box and the lid print with these faces on the bed. Keep **Inlay Depth**
at your first layer height (0.2 mm by default). Then the inlay is all on the
first layer. The printer changes filament once if it prints the inlay
first, and twice if it prints the body first (see below). A deeper inlay
changes filament on every layer that it fills.

An inlay prints cleanly only when its strokes and the gaps between them
suit the slicer's lines. The first layer of a 0.4 mm nozzle is drawn in
lines about 0.5 mm wide:

- Make every stroke a whole number of lines wide, best two: about 1 mm. A
  stroke between two and three lines gets gap fill and wavy walls.
- Keep the gaps between strokes, and the inside of letters, at least 1 mm,
  and 1.5 mm where you can, so that the body color fills them.
- Use a font with strokes of one width. A Mincho has hairlines and heavy
  strokes in one character, so most of its strokes fall between whole
  lines.

A thin sans font thickened with **Mark Stroke** or **Label Stroke** has
strokes of nearly one width, with round ends. The stroke is the font's own
stroke plus twice the setting, and the font's stroke grows with the text
size. Measured in Noto Sans CJK JP Thin:

| Text | Size | Stroke setting | Strokes within 0.1 mm of 1 mm |
| --- | --- | --- | --- |
| Japanese | 15 to 16 mm | 0.22 to 0.24 | About 80% |
| Latin capitals | 9.5 mm | 0.24 | About 85% |

Measured the same way, a brush font also works when it is large: Yuji Syuku
at 15 mm, with a **Label Stroke** of 0.1, has 2% of its strokes under
0.9 mm, and most between 1.2 and 2 mm. Zen Kaku Gothic New Light at 9.5 mm,
with a stroke of 0.25, has 90% of its strokes between 0.9 and 1.2 mm.

Dense characters need a larger size, so that the body color fits between
their strokes. 将 and 棋 need 16 mm: at 12 mm, a fifth of the space inside
them is narrower than 1.5 mm. Kaisei Tokumin ExtraBold has strokes from 0.4
to 2 mm wide at 14 mm, and does not suit an inlay.

Use the [KomaSCAD print profile](print/print-guide.md#profiles): it has
Arachne walls and one wall on the first layer. Print the body color first
on the first layer, as for the pieces. That takes two filament changes,
not one, but the body does not push into the inlay.

A printer without a filament changer cannot print a flush inlay: a manual
change between layers makes the whole first layer the inlay color.

## A traditional box

A wooden komabako is a deep, rectangular box, and its cap lid comes down most
of its height. These settings hold a 40-piece set with two spare pawns:

| Setting | Value |
| --- | --- |
| Lid Style | Cap |
| Inner Width, Inner Depth, Inner Height | 98, 78, 54 |
| Wall Thickness, Bottom Thickness | 3, 3 |
| Corner Radius, Edge Chamfer | 1.5, 0.6 |
| Lid Clearance | 0.3 |
| Lid Skirt Height | 50 |

The closed box is 104 x 84 x 60 mm with a lid of 108.6 x 88.6 mm.

## Maker's mark

The [maker's mark](makers-mark.md) (銘) is cut into the underside of the box,
into the lid top, or both: set **Mark Place**. A mark on the lid reads from
above when the box is closed. Use the same mark on the board and the komadai.

## Settings

Every setting of `komabako/komabako.scad`, in Customizer order. The
Customizer shows underscores as spaces.

### 01 - Start here

| Parameter | Default | Description |
| --- | --- | --- |
| `Output_Mode` | `"Box and lid"` | Box and Lid are one part each. Box and lid puts both on one bed. Closed shows the lid in place (F5 only). Box inlay and Lid inlay are the filled engraving of each, for a second filament (see Inlay Filament). Choices: Box and lid, Box, Lid, Box inlay, Lid inlay, Closed. |
| `Lid_Style` | `"Inro"` | Inro: the lid sits on a step, and its sides are flush with the box (印籠). Cap: the lid fits over the outside of the box. Choices: Inro, Cap. |

### 02 - Pieces

| Parameter | Default | Description |
| --- | --- | --- |
| `Piece_Count` | `40` | How many pieces the box holds. |
| `Piece_Length` | `32` | mm. Length of the largest piece, from the heel to the point. |
| `Base_Width` | `28.5` | mm. Width of the largest piece at the heel. |
| `Rear_Thickness` | `9.8` | mm. Thickness of the largest piece at the heel. |

### 03 - Inside size

| Parameter | Default | Description |
| --- | --- | --- |
| `Pieces_Per_Layer` | `10` | How many pieces lie flat in one layer. The automatic height counts the layers. |
| `Packing_Factor` | `0.76` | Fraction of a piece's thickness that one loose layer adds. Below 1 because loose pieces nest. |
| `Headroom` | `5` | mm. Space above the top layer. |
| `Inner_Width` | `0` | mm. Inside width. 0 = automatic, from the largest piece. |
| `Inner_Depth` | `0` | mm. Inside depth. 0 = automatic, from the largest piece. |
| `Inner_Height` | `0` | mm. Inside height, from the floor to the top of the box. 0 = automatic, from the layers. |

### 04 - Box

| Parameter | Default | Description |
| --- | --- | --- |
| `Wall_Thickness` | `4` | mm. Thickness of the side walls. An Inro lid takes part of it for its step. |
| `Bottom_Thickness` | `3` | mm. Thickness of the bottom. |
| `Corner_Radius` | `4` | mm. Radius of the outside corners (隅丸). |
| `Edge_Chamfer` | `0.8` | mm. 45 degree chamfer (面取り) on the outside edges of the box and the lid. |

### 05 - Lid

| Parameter | Default | Description |
| --- | --- | --- |
| `Lid_Clearance` | `0.25` | mm. Space on each side between the box and the lid. Raise it if the lid is tight. |
| `Lid_Skirt_Thickness` | `2` | mm. Thickness of the lid walls. |
| `Lid_Skirt_Height` | `12` | mm. How far the lid walls come down the box. |
| `Lid_Roof_Thickness` | `3` | mm. Thickness of the lid top. |

### 06 - Lid label

| Parameter | Default | Description |
| --- | --- | --- |
| `Label_Text` | `""` | Characters cut into the lid top, read from top to bottom along the long side, as on the paper label (題箋) of a wooden box. Empty = no label. |
| `Label_Font` | `"Kaisei Tokumin:style=ExtraBold"` | An installed font for the label. Use one with Japanese characters. |
| `Label_Size` | `0` | mm. Text size of the label characters. 0 = automatic: as large as the frame allows. |
| `Label_Min_Text_Size` | `7` | mm. Smallest text size of the label, so that it prints. The same measured values as the maker's mark apply. |
| `Label_Stroke` | `0` | mm. Thickens every stroke of the label by this much on each side, with round corners. For an inlay, a thin font thickened to strokes of two first-layer lines prints cleanly: see docs/komabako.md. |
| `Label_Frame` | `true` | A double line around the label, as on a printed box label. |
| `Label_Frame_Line` | `1` | mm. Width of the outer line of the frame. 1 mm is two first-layer lines of a 0.4 mm nozzle. Keep it a whole number of lines. |
| `Label_Frame_Inner_Line` | `1` | mm. Width of the inner line of the frame. |
| `Label_Frame_Gap` | `2` | mm. Gap between the two lines of the frame. 2 mm leaves room for a wall on each side and fill between. |
| `Label_Length` | `0.78` | The label's length, as a fraction of the lid's long side. |
| `Label_Width` | `0.42` | The label's width, as a fraction of the lid's short side. |
| `Label_Depth` | `0.6` | mm. Depth of the label and its frame. |

### 07 - Maker's mark

| Parameter | Default | Description |
| --- | --- | --- |
| `Mark_Place` | `"Underside"` | Where the mark goes: under the box, on top of the lid, or both. Choices: Underside, Lid top, Both. |
| `Mark_Line_1` | `""` | The main line of the mark (銘), on the box: your name or brand. Empty = no mark. |
| `Mark_Line_2` | `""` | A smaller line under it, such as SHOGI · 将棋. Empty = none. |
| `Mark_Line_3` | `""` | A third line under the second, in its size, font and spacing, for text that does not fit on two lines. Empty = none. |
| `Mark_Size` | `0` | mm. Text size of the main line. The second line and the emblem follow it. 0 = automatic: as large as the room allows, up to Mark Max Size. |
| `Mark_Max_Size` | `14` | mm. Automatic only: the largest text size of the main line. |
| `Mark_Line_2_Ratio` | `0.42` | Size of the second line, as a fraction of the main line. Keep Japanese characters 3 mm or larger. |
| `Mark_Min_Text_Size` | `7` | mm. Smallest size of any text in the mark, and of the emblem's character, so that it prints. The second line and the emblem grow to it. See docs/makers-mark.md for measured values. |
| `Mark_Stroke` | `0` | mm. Thickens every stroke of the mark by this much on each side, so that thin strokes print. 0.12 for a thin Mincho. |
| `Mark_Spacing_1` | `1.1` | Letter spacing of the main line: each letter's width times this. Raise it if letters run together: a gap narrower than one printed line does not print, and the letters merge. 1.1 clears it for most fonts. About 1.7 gives a wide-spaced wordmark. |
| `Mark_Spacing_2` | `1.1` | Letter spacing of the second line. Raise it if letters run together. |
| `Mark_Font_1` | `"Kaisei Tokumin:style=ExtraBold"` | An installed font for the main line. Find its exact name in Help > Font List. |
| `Mark_Font_2` | `"Kaisei Tokumin:style=ExtraBold"` | An installed font for the second line. Use one with Japanese characters for Japanese text. |
| `Mark_Emblem` | `false` | A koma above the text, with a character cut into it. |
| `Mark_Emblem_Character` | `""` | The character on the emblem, such as 王. |
| `Mark_Emblem_Font` | `""` | An installed font for the emblem's character, such as a brush font. Empty = Mark Font 1. |
| `Mark_Depth` | `0.4` | mm. Depth of the mark. |

### 08 - Filament colors and layout

| Parameter | Default | Description |
| --- | --- | --- |
| `Box_Filament` | `"Kuwa"` | Box color. Kuwa is the island mulberry of fine boxes. Custom uses Box Color. Choices: Kuwa, Kurogaki, Kaya, Wood, Black, White, Red, Blue, Green, Purple, Yellow, Orange, Silver, Gold, Glitter silver, Glitter gold, Filament 1, Filament 2, Filament 3, Custom. |
| `Lid_Filament` | `"Kuwa"` | Lid color. Custom uses Lid Color. Choices: Kuwa, Kurogaki, Kaya, Wood, Black, White, Red, Blue, Green, Purple, Yellow, Orange, Silver, Gold, Glitter silver, Glitter gold, Filament 1, Filament 2, Filament 3, Custom. |
| `Box_Color` | `[0.48, 0.23, 0.11, 1]` | [red, green, blue, opacity], 0 to 1. Used when Box Filament is Custom. |
| `Lid_Color` | `[0.62, 0.36, 0.17, 1]` | [red, green, blue, opacity], 0 to 1. Used when Lid Filament is Custom. |
| `Inlay_Filament` | `"None"` | The filament that fills the engravings (the mark and the lid label), flush with the surface. None = the engravings stay open. Choices: None, Black, White, Red, Blue, Green, Purple, Yellow, Orange, Silver, Gold, Glitter silver, Glitter gold, Kuwa, Kurogaki, Kaya, Wood, Filament 1, Filament 2, Filament 3. |
| `Inlay_Depth` | `0.2` | mm. Depth of a filled engraving. Set it to your first layer height: then the inlay is all on the first layer, and the printer changes filament once, if the slicer prints the inlay first. |
| `Print_Layout_Gap` | `10` | mm. Space between the box and the lid in Box and lid. |
