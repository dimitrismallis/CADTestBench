
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Whistle body: short, wide cylinder ---
    cyl_radius = 18.0
    cyl_height = 12.0

    body = (
        cq.Workplane("XY")
        .cylinder(cyl_height, cyl_radius)
    )

    # --- Mouthpiece block: narrow, very short, longer than cylinder diameter ---
    # The block extrudes outward from the top of the cylinder's curved surface.
    # It sits on top of the cylinder, centered, extending along the X axis
    # (longer than the diameter = 36mm, so let's use 50mm length).
    block_length = 50.0   # longer than diameter (36mm)
    block_width  = 6.0    # narrow
    block_height = 4.0    # very short

    # Position the block so its bottom face aligns with the top of the cylinder
    # and it is centered on the cylinder's top edge (at the curved surface sector).
    # We place it centered in X and Y, sitting on top of the cylinder at Z = cyl_height/2.
    block = (
        cq.Workplane("XY")
        .workplane(offset=cyl_height / 2)
        .center(0, 0)
        .box(block_length, block_width, block_height, centered=(True, True, False))
    )

    result = body.union(block)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00689273/gpt_generated.stl")