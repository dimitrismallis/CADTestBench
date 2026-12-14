
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 60.0   # longer dimension of rectangle (along X)
    rect_width  = 30.0   # shorter dimension of rectangle (along Y)
    extrude_h   = 10.0   # extrusion height

    # Semi-hexagon parameters
    # The semi-hexagon's "larger edge" (flat side) connects to the longer edge of the rectangle.
    # Its length is 2/3 of rect_length, starting at one end (left end, x = -rect_length/2).
    semi_hex_length = (2.0 / 3.0) * rect_length   # = 40.0
    # For a regular hexagon, if the flat-to-flat width is semi_hex_length,
    # then the side length s = semi_hex_length / sqrt(3)
    # and the "height" (from flat edge to opposite vertex) = s * sqrt(3)/2 * 2 ... 
    # Actually for a regular hexagon with flat edge = semi_hex_length:
    # side length s = semi_hex_length / sqrt(3)
    # The semi-hexagon protrudes outward by s * sqrt(3)/2 = semi_hex_length / 2
    s = semi_hex_length / math.sqrt(3)
    protrusion = s * math.sqrt(3) / 2   # = semi_hex_length / 2 = 20.0

    # Rectangle corners (centered at origin):
    # Bottom-left: (-rect_length/2, -rect_width/2)
    # Bottom-right: ( rect_length/2, -rect_width/2)
    # Top-right:   ( rect_length/2,  rect_width/2)
    # Top-left:    (-rect_length/2,  rect_width/2)

    rx = rect_length / 2   # 30.0
    ry = rect_width  / 2   # 15.0

    # The semi-hexagon attaches to the TOP edge of the rectangle (y = +ry),
    # starting at the LEFT end (x = -rx), spanning semi_hex_length (40.0) to the right.
    # So the flat base of the semi-hex goes from x = -rx to x = -rx + semi_hex_length.
    x_start = -rx                          # -30.0
    x_end   = -rx + semi_hex_length        # +10.0

    # The three outer vertices of the semi-hexagon (protruding upward in +Y):
    # Left vertex:   (x_start, ry)  — shared with rectangle corner
    # Mid-left:      (x_start + semi_hex_length/4, ry + protrusion)
    # Apex:          (x_start + semi_hex_length/2, ry + protrusion)  — actually two top verts
    # For a regular hexagon cut in half along the flat axis, the 3 outer points are:
    #   P1 = (x_start,                        ry)           ← base left  (shared with rect)
    #   P2 = (x_start + semi_hex_length/4,    ry + protrusion)  ← upper-left
    #   P3 = (x_start + semi_hex_length/2,    ry + protrusion)  ← upper-right  (apex top)
    # Wait — a semi-hexagon (half of regular hexagon) has 4 outer edges and 1 flat base.
    # The flat base has 2 endpoints. The 3 outer vertices (excluding base endpoints) are:
    #   Going from x_start to x_end along the top, the semi-hex has vertices:
    #   Base: (x_start, ry) and (x_end, ry)
    #   Outer: 
    #     V1 = (x_start + s/2,              ry + protrusion)
    #     V2 = (x_start + semi_

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00996368/gpt_generated.stl")