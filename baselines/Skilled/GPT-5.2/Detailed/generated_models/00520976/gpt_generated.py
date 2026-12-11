
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    base_size = 0.75
    base_height = 0.25

    cut_size = base_size / 5.0  # 0.15
    cut_depth = 0.5             # negative extrude amount (downward from top face)

    # Base block: centered on origin in XY, extruded upward from Z=0
    base = (
        cq.Workplane("XY")
        .rect(base_size, base_size)
        .extrude(base_height)
    )

    # Cut square positioned so its top-right corner coincides with base's top-right corner.
    # Since the base is centered, its top-right corner in XY is at (base_size/2, base_size/2).
    # A centered cut square of size cut_size has its top-right corner at (cx+cut_size/2, cy+cut_size/2),
    # so set center to (base_size/2 - cut_size/2, base_size/2 - cut_size/2).
    cut_center_x = base_size / 2.0 - cut_size / 2.0
    cut_center_y = base_size / 2.0 - cut_size / 2.0

    final_result = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(cut_center_x, cut_center_y)
        .rect(cut_size, cut_size)
        .cutBlind(-cut_depth)  # cut downward from the top face
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00520976/gpt_generated.stl")