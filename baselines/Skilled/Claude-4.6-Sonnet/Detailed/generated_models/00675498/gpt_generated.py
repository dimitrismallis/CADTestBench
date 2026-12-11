
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_width = 0.75        # longer side of rectangle
    rect_height = 0.664347   # shorter side of rectangle (also extrude depth)

    trap_height = 0.374227   # height of trapezoid (perpendicular distance between bases)
    trap_long_base = 0.562673  # longer base of trapezoid
    trap_short_base = 0.280836 # shorter base of trapezoid

    extrude_depth = 0.664347

    # We'll build the combined profile in the XY plane, then extrude in Z.
    #
    # Layout:
    #   - Rectangle occupies x in [0, rect_width], y in [0, rect_height]
    #   - Trapezoid attaches its longer base to the right end (x = rect_width)
    #     of the rectangle, extending further in +x direction.
    #
    # The trapezoid is a right trapezoid:
    #   - Longer base (trap_long_base) along x = rect_width, 
    #     centered on the rectangle's y-span: y in [0, trap_long_base]
    #     But trap_long_base = 0.562673 < rect_height = 0.664347,
    #     so we center it: y_offset = (rect_height - trap_long_base) / 2
    #
    # Actually, re-reading: "Attach the longer base of the trapezoid to one end of the rectangle"
    # The rectangle's end (right side) has height rect_height = 0.664347.
    # The trapezoid's longer base = 0.562673 which is less than rect_height.
    # We'll align the bottom of the trapezoid's longer base with the bottom of the rectangle.
    #
    # Right trapezoid vertices (in local coords, attached at x = rect_width):
    #   The longer base runs along x = rect_width from y=0 to y=trap_long_base
    #   The right angle is at the bottom-right corner.
    #   The shorter base is at x = rect_width + trap_height, from y=0 to y=trap_short_base
    #   (right trapezoid: one leg is perpendicular to the bases)
    #
    # Combined profile vertices (going around counterclockwise):
    # Rectangle corners:
    #   P0 = (0, 0)
    #   P1 = (rect_width, 0)
    # Trapezoid corners (continuing from P1):
    #   P2 = (rect_width + trap_height, 0)              # bottom-right of trap (right angle here)
    #   P3 = (rect_width + trap_height, trap_short_base) # top-right of trap
    #   P4 = (rect_width, trap_long_base)               # top of longer base
    # Back to rectangle:
    #   P5 = (rect_width, rect_height)                  # top-right of rectangle
    #   P6 = (0, rect_height)                           # top-left of rectangle
    # Close back to P0

    x0 = 0.0
    x1 = rect_width
    x2 = rect_width + trap_height

    y0 = 0.0
    y1 = trap_short_base
    y2 = trap_long_base
    y3 = rect_height

    # Build the profile as a closed wire using lineTo
    profile = (
        cq.Workplane("XY")
        .moveTo(x0, y0)
        .lineTo(x1, y0)
        .lineTo(x2, y0)
        .lineTo(x2, y1)
        .lineTo(x1, y2)
        .lineTo(x1, y3)
        .lineTo(x0, y3)
        .close()
    )

    # Extrude the profile
    result = profile.ex

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00675498/gpt_generated.stl")