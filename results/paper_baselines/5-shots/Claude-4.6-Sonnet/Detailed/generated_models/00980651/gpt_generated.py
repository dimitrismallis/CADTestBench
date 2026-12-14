
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    side_length = 1.47802
    hex_height = 0.5
    cyl_diameter = 1.2
    cyl_height = hex_height / 2  # 0.25 units

    # Create the hexagonal prism
    hexagon = (
        cq.Workplane("XY")
        .polygon(6, side_length * 2)  # polygon takes circumradius * 2 as diameter
        .extrude(hex_height)
    )

    # Create the cylinder on top of the hexagon
    cylinder = (
        cq.Workplane("XY")
        .workplane(offset=hex_height)
        .circle(cyl_diameter / 2)
        .extrude(cyl_height)
    )

    # Combine the hexagon and cylinder
    result = hexagon.union(cylinder)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00980651/gpt_generated.stl")