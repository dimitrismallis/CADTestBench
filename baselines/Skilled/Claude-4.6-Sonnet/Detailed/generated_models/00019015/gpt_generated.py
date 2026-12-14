
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    cyl_height = 0.468766
    cyl_diameter = 1.31858
    cyl_radius = cyl_diameter / 2.0

    prism_length = 1.5
    prism_width = 0.1875
    prism_height = 0.075

    # --- Create the cylinder centered at origin on XY plane ---
    # cylinder is centered by default in X and Y, and extends from -h/2 to +h/2 in Z
    cylinder = (
        cq.Workplane("XY")
        .cylinder(cyl_height, cyl_radius)
    )

    # --- Create the rectangular prism ---
    # The top of the cylinder is at Z = cyl_height / 2
    # We want the bottom of the prism to sit on top of the cylinder
    # So the center of the prism in Z = cyl_height/2 + prism_height/2
    prism_z_center = cyl_height / 2.0 + prism_height / 2.0

    prism = (
        cq.Workplane("XY")
        .workplane(offset=prism_z_center)
        .box(prism_length, prism_width, prism_height, centered=(True, True, True))
    )

    # --- Combine both shapes ---
    final_result = cylinder.union(prism)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00019015/gpt_generated.stl")