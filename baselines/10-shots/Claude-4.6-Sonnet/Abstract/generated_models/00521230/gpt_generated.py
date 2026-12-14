
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Cylinder dimensions
    cylinder_radius = 5       # mm
    cylinder_height = 100     # mm (long and thin)

    # Hole dimensions
    hole_diameter = 8         # slightly smaller than cylinder diameter (10mm)

    # Hole positions along Z axis (cylinder centered at Z=0, so Z ranges from -50 to +50)
    top_hole_z    =  42       # near the top
    bottom_hole_z1 = -42      # near the bottom
    bottom_hole_z2 = -34      # slightly closer to center than bottom_hole_z1

    # Create the main cylinder
    cylinder = (
        cq.Workplane("XY")
        .cylinder(cylinder_height, cylinder_radius)
    )

    # Drill hole near the top (perpendicular through the cylinder along X axis)
    result = (
        cylinder
        # Top hole
        .faces(">X").workplane(origin=(0, 0, top_hole_z))
        .center(0, top_hole_z)
        .hole(hole_diameter)
        # First bottom hole
        .faces(">X").workplane(origin=(0, 0, bottom_hole_z1))
        .center(0, bottom_hole_z1)
        .hole(hole_diameter)
        # Second bottom hole (slightly closer to center)
        .faces(">X").workplane(origin=(0, 0, bottom_hole_z2))
        .center(0, bottom_hole_z2)
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00521230/gpt_generated.stl")