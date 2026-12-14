
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    rect_w = 0.399631   # width in X
    rect_h = 0.091591   # height in Y

    # Semi-hex "tab" attached to the longer edge (top edge, +Y)
    tab_len = (2.0 / 3.0) * rect_w          # extends along X from one end
    tab_max_w = 0.188808                    # maximum width (in Y) of the tab beyond the rectangle

    extrude_h = 0.133054

    # --- Build 2D profile on XY ---
    # Rectangle centered at origin
    x_left = -rect_w / 2.0
    x_right = rect_w / 2.0
    y_bot = -rect_h / 2.0
    y_top = rect_h / 2.0

    # Tab starts at left end of rectangle and runs to x_left + tab_len
    x0 = x_left
    x1 = x_left + tab_len

    # Construct a "semi-hexagonal" outline for the tab:
    # - Base is the rectangle's top edge from x0 to x1 at y_top
    # - Outer boundary has 4 segments (making 6 sides total when including the base and the left vertical)
    #   Points chosen to create a symmetric-ish hex-like cap along the length.
    y_outer = y_top + tab_max_w
    x_mid = (x0 + x1) / 2.0
    x_q1 = x0 + tab_len / 3.0
    x_q2 = x0 + 2.0 * tab_len / 3.0

    # Create base rectangle, then union the tab polygon
    base = cq.Workplane("XY").rect(rect_w, rect_h)

    tab = (
        cq.Workplane("XY")
        .polyline([
            (x0, y_top),      # start at left end of top edge
            (x0, y_outer),    # up (left vertical side of the semi-hex)
            (x_q1, y_outer),  # along outer top
            (x_mid, y_top + tab_max_w),  # peak (kept at max width)
            (x_q2, y_outer),  # along outer top
            (x1, y_outer),    # outer top to end
            (x1, y_top),      # down to meet rectangle top edge
        ])
        .close()
    )

    profile = base.union(tab)

    # --- Extrude to 3D ---
    final_result = profile.extrude(extrude_h)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00996368/gpt_generated.stl")