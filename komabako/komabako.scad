// SPDX-License-Identifier: MIT
// Copyright (c) 2026 KomaSCAD contributors. https://github.com/Kazutadashi/koma-scad
//
// KomaSCAD komabako: a box with a lid for a set of pieces. Tested with OpenSCAD 2021.01.
// The default settings make an inro-lid box for the 40 pieces of a shogi set.
// Units are mm unless a comment says otherwise.
// Guide and every setting: docs/komabako.md.
// Keep ../lib/ next to this file's folder.

/* [01 - Start here] */
// Box and Lid are one part each. Box and lid puts both on one bed. Closed shows the lid in place (F5 only). Box inlay and Lid inlay are the filled engraving of each, for a second filament (see Inlay Filament).
Output_Mode = "Box and lid"; // [Box and lid,Box,Lid,Box inlay,Lid inlay,Closed]
// Inro: the lid sits on a step, and its sides are flush with the box (印籠). Cap: the lid fits over the outside of the box.
Lid_Style = "Inro"; // [Inro,Cap]

/* [02 - Pieces] */
// How many pieces the box holds.
Piece_Count = 40; // [1:1:500]
// mm. Length of the largest piece, from the heel to the point.
Piece_Length = 32; // [10:0.1:100]
// mm. Width of the largest piece at the heel.
Base_Width = 28.5; // [10:0.1:100]
// mm. Thickness of the largest piece at the heel.
Rear_Thickness = 9.8; // [3:0.1:30]

/* [03 - Inside size] */
// How many pieces lie flat in one layer. The automatic height counts the layers.
Pieces_Per_Layer = 10; // [1:1:100]
// Fraction of a piece's thickness that one loose layer adds. Below 1 because loose pieces nest.
Packing_Factor = 0.76; // [0.5:0.01:1.2]
// mm. Space above the top layer.
Headroom = 5; // [1:0.5:20]
// mm. Inside width. 0 = automatic, from the largest piece.
Inner_Width = 0; // [0:1:400]
// mm. Inside depth. 0 = automatic, from the largest piece.
Inner_Depth = 0; // [0:1:400]
// mm. Inside height, from the floor to the top of the box. 0 = automatic, from the layers.
Inner_Height = 0; // [0:1:300]

/* [04 - Box] */
// mm. Thickness of the side walls. An Inro lid takes part of it for its step.
Wall_Thickness = 4; // [1.2:0.2:10]
// mm. Thickness of the bottom.
Bottom_Thickness = 3; // [1.2:0.2:8]
// mm. Radius of the outside corners (隅丸).
Corner_Radius = 4; // [0:0.5:15]
// mm. 45 degree chamfer (面取り) on the outside edges of the box and the lid.
Edge_Chamfer = 0.8; // [0:0.1:3]

/* [05 - Lid] */
// mm. Space on each side between the box and the lid. Raise it if the lid is tight.
Lid_Clearance = 0.25; // [0.05:0.05:1]
// mm. Thickness of the lid walls.
Lid_Skirt_Thickness = 2; // [1.2:0.2:6]
// mm. How far the lid walls come down the box.
Lid_Skirt_Height = 12; // [3:0.5:30]
// mm. Thickness of the lid top.
Lid_Roof_Thickness = 3; // [1.2:0.2:8]

/* [06 - Lid label] */
// Characters cut into the lid top, read from top to bottom along the long side, as on the paper label (題箋) of a wooden box. Empty = no label.
Label_Text = "";
// An installed font for the label. Use one with Japanese characters.
Label_Font = "Kaisei Tokumin:style=ExtraBold";
// mm. Text size of the label characters. 0 = automatic: as large as the frame allows.
Label_Size = 0; // [0:0.5:40]
// mm. Smallest text size of the label, so that it prints. The same measured values as the maker's mark apply.
Label_Min_Text_Size = 7; // [3:0.5:20]
// mm. Thickens every stroke of the label by this much on each side, with round corners. For an inlay, a thin font thickened to strokes of two first-layer lines prints cleanly: see docs/komabako.md.
Label_Stroke = 0; // [0:0.01:0.3]
// A double line around the label, as on a printed box label.
Label_Frame = true;
// mm. Width of the outer line of the frame. 1 mm is two first-layer lines of a 0.4 mm nozzle. Keep it a whole number of lines.
Label_Frame_Line = 1; // [1:0.1:4]
// mm. Width of the inner line of the frame.
Label_Frame_Inner_Line = 1; // [1:0.1:4]
// mm. Gap between the two lines of the frame. 2 mm leaves room for a wall on each side and fill between.
Label_Frame_Gap = 2; // [1:0.1:6]
// The label's length, as a fraction of the lid's long side.
Label_Length = 0.78; // [0.3:0.01:0.95]
// The label's width, as a fraction of the lid's short side.
Label_Width = 0.42; // [0.15:0.01:0.9]
// mm. Depth of the label and its frame.
Label_Depth = 0.6; // [0.2:0.1:1.2]

/* [07 - Maker's mark] */
// Where the mark goes: under the box, on top of the lid, or both.
Mark_Place = "Underside"; // [Underside,Lid top,Both]
// The main line of the mark (銘), on the box: your name or brand. Empty = no mark.
Mark_Line_1 = "";
// A smaller line under it, such as SHOGI · 将棋. Empty = none.
Mark_Line_2 = "";
// A third line under the second, in its size, font and spacing, for text that does not fit on two lines. Empty = none.
Mark_Line_3 = "";
// mm. Text size of the main line. The second line and the emblem follow it. 0 = automatic: as large as the room allows, up to Mark Max Size.
Mark_Size = 0; // [0:0.1:40]
// mm. Automatic only: the largest text size of the main line.
Mark_Max_Size = 14; // [4:0.5:40]
// Size of the second line, as a fraction of the main line. Keep Japanese characters 3 mm or larger.
Mark_Line_2_Ratio = 0.42; // [0.2:0.01:1]
// mm. Smallest size of any text in the mark, and of the emblem's character, so that it prints. The second line and the emblem grow to it. See docs/makers-mark.md for measured values.
Mark_Min_Text_Size = 7; // [3:0.5:20]
// mm. Thickens every stroke of the mark by this much on each side, so that thin strokes print. 0.12 for a thin Mincho.
Mark_Stroke = 0; // [0:0.01:0.3]
// Letter spacing of the main line: each letter's width times this. Raise it if letters run together: a gap narrower than one printed line does not print, and the letters merge. 1.1 clears it for most fonts. About 1.7 gives a wide-spaced wordmark.
Mark_Spacing_1 = 1.1; // [0.8:0.05:3]
// Letter spacing of the second line. Raise it if letters run together.
Mark_Spacing_2 = 1.1; // [0.8:0.05:3]
// An installed font for the main line. Find its exact name in Help > Font List.
Mark_Font_1 = "Kaisei Tokumin:style=ExtraBold";
// An installed font for the second line. Use one with Japanese characters for Japanese text.
Mark_Font_2 = "Kaisei Tokumin:style=ExtraBold";
// A koma above the text, with a character cut into it.
Mark_Emblem = false;
// The character on the emblem, such as 王.
Mark_Emblem_Character = "";
// An installed font for the emblem's character, such as a brush font. Empty = Mark Font 1.
Mark_Emblem_Font = "";
// mm. Depth of the mark.
Mark_Depth = 0.4; // [0.2:0.1:1]

/* [08 - Filament colors and layout] */
// Box color. Kuwa is the island mulberry of fine boxes. Custom uses Box Color.
Box_Filament = "Kuwa"; // [Kuwa,Kurogaki,Kaya,Wood,Black,White,Red,Blue,Green,Purple,Yellow,Orange,Silver,Gold,Glitter silver,Glitter gold,Filament 1,Filament 2,Filament 3,Custom]
// Lid color. Custom uses Lid Color.
Lid_Filament = "Kuwa"; // [Kuwa,Kurogaki,Kaya,Wood,Black,White,Red,Blue,Green,Purple,Yellow,Orange,Silver,Gold,Glitter silver,Glitter gold,Filament 1,Filament 2,Filament 3,Custom]
// [red, green, blue, opacity], 0 to 1. Used when Box Filament is Custom.
Box_Color = [0.48, 0.23, 0.11, 1];
// [red, green, blue, opacity], 0 to 1. Used when Lid Filament is Custom.
Lid_Color = [0.62, 0.36, 0.17, 1];
// The filament that fills the engravings (the mark and the lid label), flush with the surface. None = the engravings stay open.
Inlay_Filament = "None"; // [None,Black,White,Red,Blue,Green,Purple,Yellow,Orange,Silver,Gold,Glitter silver,Glitter gold,Kuwa,Kurogaki,Kaya,Wood,Filament 1,Filament 2,Filament 3]
// mm. Depth of a filled engraving. Set it to your first layer height: then the inlay is all on the first layer, and the printer changes filament once, if the slicer prints the inlay first.
Inlay_Depth = 0.2; // [0.1:0.02:1]
// mm. Space between the box and the lid in Box and lid.
Print_Layout_Gap = 10; // [3:1:30]

/* [Hidden] */
version = "3.5";   // the same as VERSION in komascad.py; a test checks this
$fn = 40;
epsilon = 0.02;   // overlap that keeps boolean operations clean

include <../lib/filaments.scad>
include <../lib/shapes.scad>
include <../lib/maker_mark.scad>


// ===== 1. Sizes ===============================================================

layer_count = ceil(Piece_Count/Pieces_Per_Layer);
// The automatic floor fits about ten loose pieces side by side.
automatic_inside = max(Base_Width*3.3, Piece_Length*3);
inner_width = Inner_Width > 0 ? Inner_Width : automatic_inside;
inner_depth = Inner_Depth > 0 ? Inner_Depth : automatic_inside;
inner_height = Inner_Height > 0 ? Inner_Height : layer_count*Rear_Thickness*Packing_Factor + Headroom;
outer_width = inner_width + 2*Wall_Thickness;
outer_depth = inner_depth + 2*Wall_Thickness;
inro = Lid_Style == "Inro";

// Inro: the outer wall stops at the shoulder, and a thinner collar rises
// inside it. The lid sits on the shoulder, with its sides flush with the box.
collar_thickness = Wall_Thickness - Lid_Skirt_Thickness - Lid_Clearance;
lid_seat_gap = 0.5;   // mm between the collar top and the lid roof, so the lid rests on the shoulder
collar_height = Lid_Skirt_Height - lid_seat_gap;
box_height = Bottom_Thickness + inner_height;   // to the top of the box (the collar, for Inro)
shoulder_height = inro ? box_height - collar_height : box_height;

// The lid. Inro: the same footprint as the box. Cap: larger, around the box.
lid_opening = inro ? [outer_width, outer_depth] - 2*[Lid_Skirt_Thickness, Lid_Skirt_Thickness]
                   : [outer_width, outer_depth] + 2*[Lid_Clearance, Lid_Clearance];
lid_width = lid_opening[0] + 2*Lid_Skirt_Thickness;
lid_depth = lid_opening[1] + 2*Lid_Skirt_Thickness;
lid_height = Lid_Roof_Thickness + Lid_Skirt_Height;
lid_radius = inro ? Corner_Radius : Corner_Radius + Lid_Skirt_Thickness + Lid_Clearance;
// A cap rests its roof on the rim of the box.
closed_height = inro ? shoulder_height + lid_height : box_height + Lid_Roof_Thickness;


// The room for the mark: 3 mm in from the chamfered edges.
mark_room = [outer_width, outer_depth] - 2*[Edge_Chamfer + 3, Edge_Chamfer + 3];

// The maker's mark, from lib/maker_mark.scad: its text sizes, as large as its
// room allows, and no text below Mark Min Text Size.
mark_on = Mark_Line_1 != "" || Mark_Line_2 != "" || Mark_Line_3 != "" || Mark_Emblem;
mark_sizes = maker_mark_sizes(Mark_Line_1, Mark_Line_2, Mark_Size, Mark_Line_2_Ratio, Mark_Min_Text_Size,
                              Mark_Max_Size, Mark_Spacing_1, Mark_Spacing_2, Mark_Emblem, mark_room, Mark_Line_3);
mark_extent = maker_mark_extent(Mark_Line_1, Mark_Line_2, mark_sizes[0], mark_sizes[1], Mark_Spacing_1,
                                Mark_Spacing_2, Mark_Emblem, Mark_Min_Text_Size, Mark_Line_3);
mark_smallest_text = maker_mark_smallest_text(Mark_Line_1, Mark_Line_2, mark_sizes, Mark_Line_3);
module mark_2d() {
    maker_mark_centered_2d(Mark_Line_1, Mark_Line_2, mark_sizes[0], mark_sizes[1], Mark_Font_1, Mark_Font_2,
                           Mark_Spacing_1, Mark_Spacing_2, Mark_Emblem, Mark_Emblem_Character, Mark_Emblem_Font,
                           Mark_Stroke, Mark_Min_Text_Size, Mark_Line_3);
}
mark_under = mark_on && Mark_Place != "Lid top";
// With an inlay filament, every engraving is Inlay Depth deep, and the inlay fills it.
inlay_on = Inlay_Filament != "None";
mark_depth = inlay_on ? Inlay_Depth : Mark_Depth;
label_depth = inlay_on ? Inlay_Depth : Label_Depth;

// The lid label: characters stacked along the lid's long side, inside a
// double-line frame. Sizes are along the label [length, width].
label_on = Label_Text != "";
label_count = len(Label_Text);
lid_long = max(lid_width, lid_depth);
lid_short = min(lid_width, lid_depth);
label_outer = [lid_long*Label_Length, lid_short*Label_Width];
label_frame_band = Label_Frame ? Label_Frame_Line + Label_Frame_Gap + Label_Frame_Inner_Line : 0;
label_margin = 2.5;   // mm between the frame and the characters
label_room = label_outer - 2*[label_frame_band + label_margin, label_frame_band + label_margin];
label_pitch = 1.42;   // the distance from one character to the next, in text sizes
// A Japanese character is about 1.35 text sizes wide and 1.3 tall (see lib/maker_mark.scad).
label_size = Label_Size > 0 ? Label_Size
    : min(label_room[0]/max(1, (label_count - 1)*label_pitch + 1.3), label_room[1]/1.35);

// The label as seen from above on the closed box, its length along x. The
// characters stand with their tops toward +x, the first one at +x.
module label_2d() {
    if (Label_Frame) {
        rounded_ring_2d(label_outer, Label_Frame_Line, 0);
        inner = label_outer - 2*[Label_Frame_Line + Label_Frame_Gap, Label_Frame_Line + Label_Frame_Gap];
        translate((label_outer - inner)/2) rounded_ring_2d(inner, Label_Frame_Inner_Line, 0);
    }
    run = (label_count - 1)*label_pitch*label_size;
    for (i = [0 : label_count - 1])
        translate([label_outer[0]/2 + run/2 - i*label_pitch*label_size, label_outer[1]/2])
            rotate(-90) offset(r=Label_Stroke)
                text(Label_Text[i], size=label_size, font=Label_Font, halign="center", valign="center");
}
mark_on_lid = mark_on && Mark_Place != "Underside";


// ===== 2. Box and lid =========================================================

// The mark on the underside, mirrored so that it reads from below.
// Each engraving takes bottom: -epsilon to cut it, 0 to draw its inlay.
module signature_cut(bottom=-epsilon) {
    if (mark_under)
        translate([outer_width/2, outer_depth/2, bottom]) linear_extrude(mark_depth - bottom, convexity=20)
            mirror([1, 0, 0]) mark_2d();
}

// The mark on the lid top. The lid prints top down and turns over onto the
// box, so the mark is mirrored front to back, and reads from above when closed.
module lid_mark_cut(bottom=-epsilon) {
    if (mark_on_lid)
        translate([lid_width/2, lid_depth/2, bottom]) linear_extrude(mark_depth - bottom, convexity=20)
            mirror([0, 1, 0]) mark_2d();
}

// The lid label, cut into the lid top. Like the mark, it is mirrored front to
// back, because the lid prints top down. On a lid that is deeper than it is
// wide, the label turns to run along y.
module lid_label_cut(bottom=-epsilon) {
    if (label_on)
        translate([lid_width/2, lid_depth/2, bottom]) linear_extrude(label_depth - bottom, convexity=20)
            mirror([0, 1, 0]) rotate(lid_depth > lid_width ? 90 : 0)
                translate(-label_outer/2) label_2d();
}

module box() {
    inner_radius = max(0, Corner_Radius - Wall_Thickness);
    difference() {
        union() {
            chamfered_slab([outer_width, outer_depth, shoulder_height], Corner_Radius, Edge_Chamfer, Edge_Chamfer);
            if (inro) {
                inset = Lid_Skirt_Thickness + Lid_Clearance;
                translate([inset, inset, shoulder_height - epsilon])
                    rounded_slab([outer_width - 2*inset, outer_depth - 2*inset, collar_height + epsilon],
                                 max(0, Corner_Radius - inset));
            }
        }
        translate([Wall_Thickness, Wall_Thickness, Bottom_Thickness])
            rounded_slab([inner_width, inner_depth, inner_height + epsilon], inner_radius);
        signature_cut();
    }
}

// The lid is drawn top down, so that it prints without supports.
module lid() {
    difference() {
        chamfered_slab([lid_width, lid_depth, lid_height], lid_radius, Edge_Chamfer, Edge_Chamfer);
        lid_mark_cut();
        lid_label_cut();
        translate([Lid_Skirt_Thickness, Lid_Skirt_Thickness, Lid_Roof_Thickness])
            rounded_slab([lid_opening[0], lid_opening[1], Lid_Skirt_Height + epsilon],
                         max(0, lid_radius - Lid_Skirt_Thickness));
    }
}

// The inlays fill the engravings, flush with the surface.
module box_inlay() {
    if (inlay_on) signature_cut(0);
}
module lid_inlay() {
    if (inlay_on) {
        lid_mark_cut(0);
        lid_label_cut(0);
    }
}

inlay_rgba = inlay_on ? filament_rgba(Inlay_Filament, [0, 0, 0, 1]) : [0, 0, 0, 1];
module colored_box() {
    color(filament_rgba(Box_Filament, Box_Color)) box();
    color(inlay_rgba) box_inlay();
}
module colored_lid() {
    color(filament_rgba(Lid_Filament, Lid_Color)) lid();
    color(inlay_rgba) lid_inlay();
}

module closed_box() {
    colored_box();
    // Turn the lid over and lower it onto the box.
    lid_offset = inro ? 0 : Lid_Skirt_Thickness + Lid_Clearance;
    translate([-lid_offset, outer_depth + lid_offset, closed_height]) rotate([180, 0, 0]) colored_lid();
}


// ===== 3. Checks ==============================================================

assert(inner_width > Base_Width && inner_depth > Piece_Length,
    "The inside must be larger than the largest piece. Raise Inner Width and Inner Depth, or set them to 0.");
assert(inner_height > Rear_Thickness, "The inside must be taller than the largest piece. Raise Inner Height, or set it to 0.");
assert(!inro || collar_thickness >= 1.2,
    str("The Inro step leaves a collar only ", collar_thickness, " mm thick. Raise Wall Thickness, ",
        "or reduce Lid Skirt Thickness."));
assert(!inro || shoulder_height > Bottom_Thickness + 2*Edge_Chamfer,
    "The lid comes down below the floor of the box. Reduce Lid Skirt Height.");
assert(2*Edge_Chamfer < min(Lid_Skirt_Thickness, Wall_Thickness) + Lid_Roof_Thickness,
    "Edge Chamfer is too large.");
assert(!mark_on || mark_depth < min(Bottom_Thickness, Lid_Roof_Thickness) - 0.6,
    "The mark is too deep for the bottom or the lid. Reduce Mark Depth.");
assert(!mark_on || (mark_extent[0] < mark_room[0] && mark_extent[1] < mark_room[1]),
    str("The maker's mark (about ", mark_extent[0], " x ", mark_extent[1], " mm) does not fit on the box (",
        mark_room[0], " x ", mark_room[1], " mm). Set Mark Size to 0 (automatic), reduce the letter spacing, or shorten the lines."));
assert(!mark_on || mark_smallest_text >= Mark_Min_Text_Size - 0.001,
    str("The maker's mark text would be ", round(mark_smallest_text*10)/10, " mm, smaller than Mark Min Text Size (",
        Mark_Min_Text_Size, " mm), and would not print. Set Mark Size to 0 (automatic) or larger, ",
        "reduce the letter spacing, or shorten the main line."));
assert(!(label_on && mark_on_lid), "The lid label and a maker's mark on the lid top overlap. Set Mark Place to Underside, or clear Label Text.");
assert(!label_on || label_depth < Lid_Roof_Thickness - 0.6, "The lid label is too deep for the lid. Reduce Label Depth.");
assert(!label_on || label_size >= Label_Min_Text_Size - 0.001,
    str("The lid label text would be ", round(label_size*10)/10, " mm, smaller than Label Min Text Size (",
        Label_Min_Text_Size, " mm), and would not print. Use fewer characters, or raise Label Length and Label Width."));
assert(!label_on || (label_room[0] > 0 && label_room[1] > 0
                     && (label_count - 1)*label_pitch*label_size + 1.3*label_size <= label_room[0] + 0.001
                     && 1.35*label_size <= label_room[1] + 0.001),
    "The lid label characters do not fit in the label. Set Label Size to 0 (automatic), or raise Label Length and Label Width.");
assert(inlay_on || (Output_Mode != "Box inlay" && Output_Mode != "Lid inlay"),
    "Box inlay and Lid inlay need an Inlay Filament. Set one, or select Box or Lid.");
assert(Output_Mode != "Closed" || $preview, "Closed is F5 only. Select Box, Lid, or Box and lid to export an STL.");

// Information in the Console.
if (label_on)
    echo(str("Lid label: ", round(label_outer[0]), " x ", round(label_outer[1]), " mm. Text ",
             round(label_size*10)/10, " mm."));
if (mark_on)
    echo(str("Maker's mark: about ", round(mark_extent[0]), " x ", round(mark_extent[1]), " mm. Main line ",
             round(mark_sizes[0]*10)/10, " mm, second line ", round(mark_sizes[1]*10)/10, " mm."));
echo(str("KomaSCAD komabako ", version, ". Closed: ", outer_width, " x ", outer_depth, " x ", closed_height,
         " mm. Inside: ", inner_width, " x ", inner_depth, " x ", inner_height, " mm. Layers: ", layer_count, "."));


// ===== 4. Output ==============================================================

if (Output_Mode == "Box") color(filament_rgba(Box_Filament, Box_Color)) box();
else if (Output_Mode == "Lid") color(filament_rgba(Lid_Filament, Lid_Color)) lid();
else if (Output_Mode == "Box inlay") color(inlay_rgba) box_inlay();
else if (Output_Mode == "Lid inlay") color(inlay_rgba) lid_inlay();
else if (Output_Mode == "Closed") closed_box();
else {
    // An STL has one color, so F6 here draws the inlays as part of the solid.
    colored_box();
    translate([outer_width + Print_Layout_Gap, 0, 0]) colored_lid();
}
