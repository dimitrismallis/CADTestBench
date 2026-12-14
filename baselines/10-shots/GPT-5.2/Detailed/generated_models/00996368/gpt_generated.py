
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    rect_w = 0.399631
    rect_h = 0.091591
    ext_len = rect_w * (2.0 / 3.0)          # semi-hex section length along rectangle long edge
    hex_max_w = 0.188808                    # maximum width outward from the rectangle edge
    extrude_h = 0.133054

    # Build the 2D profile in the XY plane:
    # Rectangle spans X: [0, rect_w], Y: [0, rect_h]
    #
    # Semi-hexagonal "bump" attached to the longer edge (top edge at y=rect_h),
    # starting at x=0 and extending to x=ext_len.
    # Use 6 vertices forming a half-hex-like profile above the top edge.
    x0 = 0.0
    x1 = ext_len / 4.0
    x2 = ext_len / 2.0
    x3 = 3.0 * ext_len / 4.0
    x4 = ext_len

    y_base = rect_h
    y_peak = rect_h + hex_max_w

    profile = (
        cq.Workplane("XY")
        # Rectangle
        .moveTo(0, 0)
        .lineTo(rect_w, 0)
        .lineTo(rect_w, rect_h)
        .lineTo(ext_len, rect_h)  # stop at start of bump region end
        # Semi-hexagonal section (top bump)
        .lineTo(x3, y_base)       # ensure on base (already), keeps path explicit
        .lineTo(x3, y_base)       # no-op point; harmless
    )

    # Rebuild cleanly as a single wire to avoid any ambiguity
    pts = [
        (0.0, 0.0),
        (rect_w, 0.0),
        (rect_w, rect_h),
        (ext_len, rect_h),

        # semi-hex vertices going leftward back to x=0 along the top edge
        (x3, y_base),
        (x2, y_peak),
        (x1, y_base),
        (x0, y_base),

        # close rectangle remaining top edge and left edge
        (0.0, rect_h),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_h)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00996368/gpt_generated.stl")