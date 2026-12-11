
import cadquery as cq

Looking at this problem, I need to:

1. Create a rectangle
2. Attach a semi-hexagonal section to one of the longer edges, where the semi-hexagon's length is 2/3 of the rectangle's length, starting at one end
3. Extrude the combined sketch

Let me think about the geometry:
- Rectangle: let's say 60mm × 30mm (length × width)
- Semi-hexagon: attached to the longer edge (60mm side), length = 2/3 × 60 = 40mm
- A regular hexagon has 6 sides. A "semi-hexagon" is half of it — 3 sides forming a bump shape (like a D-shape). The flat edge connects to the rectangle's longer side.

For a regular semi-hexagon with flat edge of length `L` (= 40mm):
- The flat edge spans 40mm
- A regular hexagon has all sides equal, so each side = L/2 = 20mm
- The two angled sides go out at 60° from the flat edge
- The bump extends outward by `L/2 * sin(60°) = 20 * (√3/2) = 10√3 ≈ 17.32mm`

The semi-hexagon starts at one end of the rectangle (x=0 to x=40mm along the longer edge).

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rectangle dimensions
    rect_length = 60.0   # along X
    rect_width  = 30.0   # along Y
    extrude_h   = 10.0   # extrusion height

    # Semi-hexagon parameters
    # Flat edge length = 2/3 of rect_length, starting at x=0
    sh_length = (2.0 / 3.0) * rect_length   # = 40 mm
    side = sh_length / 2.0                   # each hex side = 20 mm (regular hexagon)
    bump = side * math.sin(math.radians(60)) # outward extent ≈ 17.32 mm

    # The semi-hexagon is attached to the bottom edge (y=0) of the rectangle.
    # Rectangle corners (going counter-clockwise from origin):
    #   (0,0) -> (rect_length,0) -> (rect_length, rect_width) -> (0, rect_width) -> back
    #
    # Semi-hexagon replaces part of the bottom edge from x=0 to x=sh_length,
    # bulging downward (negative Y direction).
    #
    # Semi-hexagon vertices along the bottom (y=0), going left to right:
    #   P0 = (0, 0)                  -- start of flat edge / corner of rectangle
    #   P1 = (side, -bump)           -- first angled side end
    #   P2 = (sh_length - side, -bump) -- top of bump (horizontal side)
    #   P3 = (sh_length, 0)          -- end of flat edge

    P0 = (0,           0)
    P1 = (side,        -bump)
    P2 = (sh_length - side, -bump)
    P3 = (sh_length,   0)

    # Full profile vertices (counter-clockwise):
    # Start at P0, go around semi-hex (downward), then along bottom edge to
    # rect_length, up the right side, across the top, down the left side back to P0.
    pts = [
        P0,                              # (0, 0)
        P1,                              # (20, -17.32)
        P2,                              # (20, -17.32) -> wait, need correct coords
        P3,                              # (40, 0)
        (rect_length, 0),                # (60, 0)
        (rect_length, rect_width),       # (60, 30)
        (0,           rect_width),       # (0, 30)
    ]

    result = (
        cq.Workplane("XY")

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00996368/gpt_generated.stl")