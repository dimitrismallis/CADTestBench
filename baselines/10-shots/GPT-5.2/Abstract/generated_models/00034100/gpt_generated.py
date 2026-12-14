
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    rect_len = 80.0   # X direction (long)
    rect_wid = 40.0   # Y direction (short)
    rect_h   = 20.0   # Z height

    hole_d   = 18.0
    # Place the hole "above the midpoint" of the rectangle (toward +Y)
    hole_y_offset = rect_wid * 0.20  # adjust as desired

    # Slit (wire-cutter-like) parameters
    slit_width = 1.2                 # thin slit width
    slit_end_margin = 0.0            # 0 => reaches the outer short edge
    slit_fillet = 0.6                # rounds slit edges to look "wire-cut"

    # --- Base block ---
    block = (
        cq.Workplane("XY")
        .box(rect_len, rect_wid, rect_h, centered=True)
    )

    # --- Circular hole (cut from top face downward) ---
    block_with_hole = (
        block
        .faces(">Z").workplane()
        .center(0, hole_y_offset)
        .circle(hole_d / 2.0)
        .cutBlind(-rect_h)  # negative extrude to cut through the block
    )

    # --- Slit from the "top" of the circular hole to the short edge (+Y) ---
    # Start point: top of the circle in the top face sketch (x=0, y=hole_y_offset + r)
    r = hole_d / 2.0
    y_start = hole_y_offset + r
    y_end = (rect_wid / 2.0) - slit_end_margin

    # Create a thin slot-like cut (rectangle) and fillet its vertical edges
    slit_len = max(0.01, y_end - y_start)
    slit_center_y = (y_start + y_end) / 2.0

    result = (
        block_with_hole
        .faces(">Z").workplane()
        .center(0, slit_center_y)
        .rect(slit_width, slit_len)
        .cutBlind(-rect_h)  # through cut
    )

    # Fillet the slit edges to give a "wire-cutter" look (rounded cut edges)
    # We fillet vertical edges created by the slit cut.
    try:
        result = result.edges("|Z").fillet(slit_fillet)
    except Exception:
        # If filleting fails due to geometry/kernel tolerance, return unfilleted result
        pass

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00034100/gpt_generated.stl")