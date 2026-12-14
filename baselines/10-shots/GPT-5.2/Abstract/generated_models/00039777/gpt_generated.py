
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    thickness = 12.0

    # Base "pentagon-like" footprint (symmetric about Y axis)
    w_bottom = 80.0     # overall width at bottom
    w_top = 50.0        # overall width near the top
    h = 55.0            # overall height

    # Create the "broken" top edges:
    # Each of the two top edges is split into two segments with a very obtuse angle (~180 deg).
    # We do this by inserting a small "kink" point on each top edge.
    kink_dx = 0.6       # small horizontal offset for the kink (mm)
    kink_drop = 0.25    # small vertical drop for the kink (mm)

    # Define points in CCW order.
    # Shape: bottom edge -> right side -> right-top broken edge (2 segments) -> top apex -> left-top broken edge (2 segments) -> left side
    p0 = (-w_bottom/2, 0.0)
    p1 = ( w_bottom/2, 0.0)
    p2 = ( w_top/2,    h*0.62)

    # Right "top edge" is split: p2 -> p2k -> p3
    p2k = (p2[0] - kink_dx, p2[1] + kink_drop)  # tiny kink, making the angle very close to 180°

    p3 = (0.0, h)  # top apex

    # Left "top edge" is split: p3 -> p4k -> p4
    p4 = (-w_top/2, h*0.62)
    p4k = (p4[0] + kink_dx, p4[1] + kink_drop)

    pts = [p0, p1, p2, p2k, p3, p4k, p4]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(thickness)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00039777/gpt_generated.stl")