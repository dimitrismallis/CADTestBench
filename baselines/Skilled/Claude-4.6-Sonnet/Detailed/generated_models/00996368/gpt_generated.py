
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_width = 0.399631    # length along X
    rect_height = 0.091591   # height along Y
    extrude_depth = 0.133054

    # Semi-hexagonal section parameters
    hex_length = rect_width * (2.0 / 3.0)   # extends 2/3 of rectangle length
    hex_max_width = 0.188808                  # maximum width (protrusion in Y)

    # --- Build the combined profile as a closed wire ---
    # Strategy:
    # 1. Draw the rectangle base
    # 2. On the top edge (y = rect_height), attach a semi-hexagonal bump
    #    that starts at x=0 and extends to x=hex_length
    #    The semi-hex has 3 segments forming a trapezoid-like hex profile:
    #    - angled up from (0, rect_height) to (hex_length/2, rect_height + hex_max_width)
    #    - angled back down to (hex_length, rect_height)
    #    This gives a triangular/hex-like protrusion (3 points = semi-hex top)
    #
    # A regular semi-hexagon has 4 points on top (3 segments):
    # Going from left to right:
    #   p0 = (0, rect_height)
    #   p1 = (hex_length * 1/3, rect_height + hex_max_width)  -- first peak
    #   p2 = (hex_length * 2/3, rect_height + hex_max_width)  -- flat top
    #   p3 = (hex_length, rect_height)
    # This mimics a semi-hexagon (half of a regular hexagon)

    x0 = 0.0
    y0 = 0.0
    x1 = rect_width
    y1 = rect_height

    # Semi-hex points along the top edge (left side of rectangle)
    hx0 = 0.0
    hx1 = hex_length / 3.0
    hx2 = hex_length * 2.0 / 3.0
    hx3 = hex_length

    hy_base = rect_height
    hy_peak = rect_height + hex_max_width

    # Build the closed profile using lineTo
    # Start at bottom-left corner, go clockwise:
    # Bottom edge: left to right
    # Right edge: up
    # Top edge (right portion, no hex): right to hex_end
    # Semi-hex: hex_end back to 0 (going right to left along top)
    # Left edge: down to start

    result = (
        cq.Workplane("XY")
        .moveTo(x0, y0)                          # bottom-left
        .lineTo(x1, y0)                          # bottom-right
        .lineTo(x1, y1)                          # top-right
        # Top edge from right to hex_length (no hex in this region)
        .lineTo(hx3, hy_base)                    # move left to where hex ends
        # Semi-hex going right to left (reverse order)
        .lineTo(hx2, hy_peak)                    # up to flat top right
        .lineTo(hx1, hy_peak)                    # across flat top
        .lineTo(hx0, hy_base)                    # down to top-left corner
        # Left edge back to start
        .lineTo(x0, y0)                          # back to bottom-left
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00996368/gpt_generated.stl")