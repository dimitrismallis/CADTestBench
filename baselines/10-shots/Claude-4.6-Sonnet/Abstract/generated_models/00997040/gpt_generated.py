
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    W = 100.0          # base rectangle width
    h = W / 20.0       # rectangle height = 5mm
    s1 = W / 2.0       # first square side = 50mm
    s2 = s1 - h        # second square side slightly smaller = 45mm
    depth = 20.0 * W   # extrusion depth = 2000mm

    # Define the closed profile vertices (going around counterclockwise):
    # Start at bottom-left of rectangle (0, 0)
    # Rectangle bottom: (0,0) -> (W/2, 0)  [using half-width as W, centered at 0]
    # Actually let's place rectangle from x=0 to x=W, y=0 to y=h
    # Rectangle corners: BL(0,0), BR(W,0), TR(W,h), TL(0,h)
    # Square 1: bottom-right at (W, h), side = W/2
    #   BR=(W, h), BL=(W/2, h), TL=(W/2, h+s1), TR=(W, h+s1)
    # Square 2: bottom-right at (W, h+s1), side = s2
    #   BR=(W, h+s1), BL=(W-s2, h+s1), TL=(W-s2, h+s1+s2), TR=(W, h+s1+s2)

    # Closed polygon vertices (counterclockwise):
    pts = [
        (0,       0),           # BL of rectangle
        (W,       0),           # BR of rectangle
        (W,       h),           # TR of rectangle = BR of square1
        (W,       h + s1),      # TR of square1 = BR of square2
        (W,       h + s1 + s2), # TR of square2
        (W - s2,  h + s1 + s2), # TL of square2
        (W - s2,  h + s1),      # BL of square2 = TL of square1
        (W/2,     h + s1),      # TL of square1
        (W/2,     h),           # BL of square1
        (0,       h),           # TL of rectangle
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997040/gpt_generated.stl")