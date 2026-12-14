
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    rect_len = 0.75
    width = 0.042
    rect_h = 0.0018  # thin base rectangle height

    sq1 = 0.021      # first square side
    sq2 = 0.0192     # second (slightly smaller) square side

    depth = 0.84     # ~20 * width

    # Coordinate system:
    # Build a 2D side/profile in the XY plane, then extrude along +Z.
    # Place the thin rectangle from x=0..rect_len and y=0..rect_h.
    #
    # First square:
    # - bottom-right aligns with top-right of rectangle: (rect_len, rect_h)
    # - bottom-left aligns with vertical centerline of rectangle: x = rect_len/2
    # => sq1 must span from x=rect_len - sq1 .. rect_len, and that equals rect_len/2 .. rect_len
    # which is satisfied by sq1 = rect_len/2; here we trust the prompt dimensions.

    # Define key x positions
    x0 = 0.0
    xR = rect_len
    xC = rect_len / 2.0  # rectangle centerline in x

    # Base rectangle top
    y0 = 0.0
    y1 = rect_h

    # First square extents
    # bottom-right at (xR, y1)
    xA = xR - sq1
    y2 = y1 + sq1  # top of first square

    # Second square extents:
    # bottom-right aligns with top-right of first square => (xR, y2)
    # so it spans x = xR - sq2 .. xR, y = y2 .. y2 + sq2
    y3 = y2 + sq2  # top of second square

    # Construct a closed polyline around the outer boundary
    pts = [
        (x0, y0),     # bottom-left of base
        (xR, y0),     # bottom-right of base
        (xR, y1),     # up to top-right of base
        (xA, y1),     # left along base top to where first square begins
        (xA, y2),     # up to top-left of first square
        (xR, y2),     # right to top-right of first square (also bottom-right of second square)
        (xR, y3),     # up to top-right of second square
        (xR - sq2, y3),  # left to top-left of second square
        (xR - sq2, y2),  # down to bottom-left of second square
        (xA, y2),     # back to top-left of first square (same point as earlier)
        (xA, y1),     # down to base top
        (x0, y1),     # left to top-left of base
    ]

    profile = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
    )

    final_result = profile.extrude(depth)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997040/gpt_generated.stl")