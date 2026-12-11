
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define dimensions
    hex_radius = 20       # Circumradius of the hexagon (mm)
    hex_height = 30       # Height of the hexagonal prism (mm)

    # Cylinder is slightly smaller than the hexagon's inscribed circle (apothem)
    hex_apothem = hex_radius * math.cos(math.radians(30))  # ~17.32mm
    cyl_radius = hex_apothem * 0.9   # Slightly smaller than the inscribed circle
    cyl_height = hex_height / 2      # Half the height of the hexagon

    # Create the hexagonal base prism
    hex_prism = (
        cq.Workplane("XY")
        .polygon(6, hex_radius * 2)   # polygon takes diameter (2 * circumradius)
        .extrude(hex_height)
    )

    # Create the cylinder on top of the hexagonal prism
    cylinder = (
        cq.Workplane("XY")
        .workplane(offset=hex_height)  # Start at the top of the hex prism
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # Combine the two shapes
    result = hex_prism.union(cylinder)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00980651/gpt_generated.stl")