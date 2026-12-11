
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    base_len = 80.0   # X size
    base_wid = 50.0   # Y size
    base_h   = 12.0   # Z height

    # L-shape parameters (on top face)
    leg_x = 45.0      # length of L along +X from the chosen corner
    leg_y = 35.0      # length of L along +Y from the chosen corner
    thickness = 12.0  # thickness of the L "arms"
    l_h = 20.0        # height of the L block

    # Choose which corner to align to: top-right corner of the base (+X,+Y)
    corner_x = base_len / 2.0
    corner_y = base_wid / 2.0

    # --- Base block: sketch rectangle then extrude ---
    base = cq.Workplane("XY").rect(base_len, base_wid).extrude(base_h)

    # --- L-shaped sketch on top, aligned to a corner, then extrude ---
    # Build the L as the union of two rectangles (one along X, one along Y),
    # both anchored at the selected corner and extending inward.
    l_block = (
        base.faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints([(corner_x, corner_y)])
        # First leg: along -X from the corner
        .rect(leg_x, thickness, centered=False)
        # Second leg: along -Y from the corner
        .rect(thickness, leg_y, centered=False)
        .extrude(l_h, combine=True)
    )

    final_result = l_block
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00998012/gpt_generated.stl")