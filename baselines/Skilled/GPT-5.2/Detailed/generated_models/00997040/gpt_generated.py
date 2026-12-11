
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    rect_len = 0.75
    rect_h   = 0.0018

    sq1 = 0.021
    sq2 = 0.0192

    depth = 0.84  # ~20 * 0.042

    # Coordinate system: sketch in XY, extrude along +Z
    # Base thin rectangle: from x=0..rect_len, y=0..rect_h
    # Square 1: bottom-right at (rect_len, rect_h), bottom-left at (rect_len/2, rect_h)
    # Square 2: bottom-right at (rect_len, rect_h + sq1), extends left by sq2 and up by sq2
    x0, x1 = 0.0, rect_len
    y0, y1 = 0.0, rect_h

    # Square 1 extents
    sq1_xr = x1
    sq1_xl = x1 - sq1
    sq1_yb = y1
    sq1_yt = y1 + sq1

    # Square 2 extents (bottom-right aligned to top-right of square 1)
    sq2_xr = x1
    sq2_xl = x1 - sq2
    sq2_yb = sq1_yt
    sq2_yt = sq2_yb + sq2

    # Build a single closed outline (union silhouette) as a polyline:
    # (0,0) -> (0,rect_h) -> (rect_len/2,rect_h) -> (rect_len/2,rect_h+sq1)
    # -> (rect_len-sq2,rect_h+sq1) -> (rect_len-sq2,rect_h+sq1+sq2)
    # -> (rect_len,rect_h+sq1+sq2) -> (rect_len,0) -> close
    profile = (
        cq.Workplane("XY")
        .moveTo(x0, y0)
        .lineTo(x0, y1)
        .lineTo(rect_len / 2.0, y1)
        .lineTo(rect_len / 2.0, sq1_yt)
        .lineTo(sq2_xl, sq2_yb)
        .lineTo(sq2_xl, sq2_yt)
        .lineTo(x1, sq2_yt)
        .lineTo(x1, y0)
        .close()
    )

    final_result = profile.extrude(depth)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997040/gpt_generated.stl")