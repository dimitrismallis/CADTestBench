
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    cylinder_radius = 10.0
    cylinder_height = 40.0
    cap_radius = 15.0
    cap_thickness = 5.0
    cap_offset = 5.0  # how far from the top the cap sits

    # --- Create the main cylinder ---
    cylinder = (
        cq.Workplane("XY")
        .circle(cylinder_radius)
        .extrude(cylinder_height)
    )

    # --- Create the larger cap circle near the top of the cylinder ---
    # Place the workplane near the top: at height = cylinder_height - cap_offset
    cap_z = cylinder_height - cap_offset

    cap = (
        cq.Workplane("XY")
        .workplane(offset=cap_z)
        .circle(cap_radius)
        .extrude(cap_thickness)
    )

    # --- Combine both parts ---
    final_result = cylinder.union(cap)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00982481/gpt_generated.stl")