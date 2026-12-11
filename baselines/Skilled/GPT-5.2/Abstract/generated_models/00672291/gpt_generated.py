
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    leg_x = 120.0          # length of horizontal leg (X direction)
    leg_y = 60.0           # length of vertical leg (Y direction)
    thickness = 6.0        # wall thickness of the L profile
    extrude_len = 20.0     # bracket depth (Z extrusion)

    # L profile as an outer rectangle minus an inner rectangle (offset by thickness)
    # Outer: leg_x by leg_y
    # Inner: (leg_x - thickness) by (leg_y - thickness), shifted to the top-right
    l_profile = (
        cq.Workplane("XY")
        .rect(leg_x, leg_y)  # outer boundary centered at origin
        .moveTo(thickness / 2.0, thickness / 2.0)
        .rect(leg_x - thickness, leg_y - thickness)  # inner cutout
        .extrude(extrude_len)
    )

    final_result = l_profile
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00672291/gpt_generated.stl")