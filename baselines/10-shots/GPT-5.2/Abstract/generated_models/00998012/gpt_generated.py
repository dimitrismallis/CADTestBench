
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    base_len = 80.0
    base_wid = 50.0
    base_h   = 12.0

    # L-shape parameters (placed on top, aligned to the +X,+Y corner of the base)
    leg_x = 35.0   # length of leg along X (from the corner inward)
    leg_y = 30.0   # length of leg along Y (from the corner inward)
    leg_t = 10.0   # thickness of each leg (width of the "L" arms)
    l_h   = 18.0   # height of the L-shaped block

    # --- Base rectangular block ---
    base = cq.Workplane("XY").box(base_len, base_wid, base_h, centered=True)

    # --- L-shaped sketch on top face, aligned to one corner ---
    # We'll sketch in the top face workplane and build an L profile by subtracting
    # an inner rectangle from an outer rectangle, both anchored at the same corner.
    top = base.faces(">Z").workplane()

    # Corner coordinates in the top face sketch plane (since base is centered)
    x0 = base_len / 2.0
    y0 = base_wid / 2.0

    # Outer rectangle spans from the corner inward by (leg_x, leg_y)
    outer = [
        (x0,         y0),
        (x0 - leg_x, y0),
        (x0 - leg_x, y0 - leg_y),
        (x0,         y0 - leg_y),
    ]

    # Inner "cutout" rectangle to form the L (offset by leg thickness)
    inner = [
        (x0 - leg_t,         y0 - leg_t),
        (x0 - leg_x,         y0 - leg_t),
        (x0 - leg_x,         y0 - leg_y),
        (x0 - leg_t,         y0 - leg_y),
    ]

    l_block = (
        top
        .polyline(outer).close()
        .polyline(inner).close()
        .extrude(l_h)
    )

    final_result = base.union(l_block)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00998012/gpt_generated.stl")