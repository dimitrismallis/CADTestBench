
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    w = 10.0                 # width of the base thin rectangle
    h = w / 20.0             # minimal height (~1/20th width)
    s1 = w / 2.0             # first square side (~half the rectangle width)
    s2 = s1 * 0.85           # second square side (just smaller than first)
    depth = 20.0 * w         # extrusion depth (~20x rectangle width)

    # Coordinate setup:
    # Base rectangle spans x in [-w/2, +w/2], y in [0, h]
    # First square: bottom-right at (w/2, h), side s1
    # Second square: bottom-right at (w/2, h+s1), side s2

    xL = -w / 2.0
    xR =  w / 2.0
    y0 = 0.0
    y1 = h

    # First square extents
    x1L = xR - s1
    x1R = xR
    y1B = y1
    y1T = y1 + s1

    # Second square extents
    x2L = xR - s2
    x2R = xR
    y2B = y1T
    y2T = y1T + s2

    # Build a single closed outline (union silhouette) as a polyline.
    # This outline traces the exterior boundary of the combined rectangles/squares.
    pts = [
        (xL, y0),      # bottom-left of base
        (xR, y0),      # bottom-right of base
        (xR, y2T),     # up along right side to top of second square
        (x2L, y2T),    # left along top of second square
        (x2L, y2B),    # down left side of second square to its bottom
        (x1L, y2B),    # left to the left edge of first square at y=y1T
        (x1L, y1B),    # down left side of first square to y=h
        (xL, y1B),     # left along top of base rectangle
        (xL, y0)       # close
    ]

    profile = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
    )

    final_result = profile.extrude(depth)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997040/gpt_generated.stl")