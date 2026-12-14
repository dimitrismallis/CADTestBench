
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define dimensions
    cylinder_radius = 10      # mm
    cylinder_height = 40      # mm
    cap_radius = 16           # mm (larger than cylinder)
    cap_thickness = 5         # mm
    cap_offset = 35           # mm from base (near top of cylinder)

    # Create the main cylinder
    cylinder = (
        cq.Workplane("XY")
        .circle(cylinder_radius)
        .extrude(cylinder_height)
    )

    # Create the larger cap disc near the top of the cylinder
    cap = (
        cq.Workplane("XY")
        .workplane(offset=cap_offset)
        .circle(cap_radius)
        .extrude(cap_thickness)
    )

    # Combine the cylinder and the cap
    result = cylinder.union(cap)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00982481/gpt_generated.stl")