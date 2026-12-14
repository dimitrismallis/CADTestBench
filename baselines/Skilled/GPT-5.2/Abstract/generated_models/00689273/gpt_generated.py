
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    cyl_d = 30.0
    cyl_r = cyl_d / 2.0
    cyl_h = 12.0  # short, wide cylinder

    # Rectangular "mouthpiece" block
    block_len = 45.0          # longer than cylinder diameter
    block_w   = 10.0          # narrow
    block_h   = 6.0           # very short (in Z)
    radial_out = 8.0          # how far it protrudes outward from curved surface

    # --- Base cylinder ---
    base = cq.Workplane("XY").cylinder(cyl_h, cyl_r)

    # --- Add rectangular block from a sector of the curved surface ---
    # Place the block so it:
    # - sits on the top of the cylinder (bottom of block at z = +cyl_h/2)
    # - is centered in X (tangent direction) and Z (on top face)
    # - protrudes outward in +Y from the cylinder's curved surface
    #
    # Cylinder is centered at origin, so:
    # top face is at z = +cyl_h/2
    # curved surface at +Y is at y = +cyl_r
    block = (
        cq.Workplane("XY")
        .box(block_len, radial_out, block_h, centered=(True, False, False))
        .translate((0, cyl_r, cyl_h / 2.0))
    )

    final_result = base.union(block)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00689273/gpt_generated.stl")