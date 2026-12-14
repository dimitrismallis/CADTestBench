
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    cyl_d = 20.0          # cylinder diameter (thin)
    cyl_r = cyl_d / 2.0
    cyl_h = 160.0         # long

    hole_d = 16.0         # slightly smaller than cylinder diameter
    hole_r = hole_d / 2.0

    # Hole placement (on a side face, cutting radially through the cylinder)
    z_top = cyl_h/2.0 - 25.0
    z_bot1 = -cyl_h/2.0 + 25.0
    z_bot2 = -cyl_h/2.0 + 45.0

    # "Near the bottom" holes: one slightly closer to the cylinder center (smaller radial offset)
    # These offsets are measured from the cylinder axis in the workplane on the side face.
    y_off_bot_far = 0.0
    y_off_bot_close = -2.0  # slightly closer to center than the other bottom hole

    # --- Base cylinder (axis along Z) ---
    base = cq.Workplane("XY").cylinder(cyl_h, cyl_r)

    # --- Radial holes: sketch circles on the +X side face and cut through ---
    # Using the +X face workplane: its 2D axes are (Y, Z), and the cut direction is along X.
    holes = (
        base
        .faces(">X").workplane(centerOption="CenterOfMass")
        .pushPoints([
            (0.0, z_top),          # near top
            (y_off_bot_far, z_bot1),   # near bottom
            (y_off_bot_close, z_bot2), # near bottom, slightly closer to center
        ])
        .circle(hole_r)
        .cutThruAll()
    )

    final_result = holes
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00521230/gpt_generated.stl")