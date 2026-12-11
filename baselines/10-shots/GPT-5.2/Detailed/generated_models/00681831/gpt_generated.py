
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as given)
    diameter = 0.955953
    radius = diameter / 2.0
    width = 0.295686

    trap_base = 0.163062
    trap_top = trap_base  # as specified
    offset = 0.698688
    trap_h = diameter - offset  # height of trapezium cut

    # Place the trapezium as a small notch taken from the "top" of the circle (+Y).
    # Build a centered trapezoid whose top edge lies on y=radius and extends downward by trap_h.
    y_top = radius
    y_bottom = radius - trap_h

    trapezoid_pts = [
        (-trap_top / 2.0, y_top),
        ( trap_top / 2.0, y_top),
        ( trap_base / 2.0, y_bottom),
        (-trap_base / 2.0, y_bottom),
    ]

    sketch = (
        cq.Workplane("XY")
        .circle(radius)
        .cut(cq.Workplane("XY").polyline(trapezoid_pts).close())
    )

    solid = sketch.extrude(width)

    # Translate by (0, width/2, -0.272116)
    result = solid.translate((0.0, width / 2.0, -0.272116))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00681831/gpt_generated.stl")