
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_diameter = 0.702675
    outer_radius = outer_diameter / 2
    wall_thickness = 0.049281
    inner_radius = outer_radius - wall_thickness
    width = 0.75

    # Create hollow cylinder (tube) along Z axis
    hollow_cylinder = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(width)
    )

    # Create a box to cut out a sector
    # The box has dimensions: outer_diameter x outer_diameter x width
    # Position it so it cuts away a portion of the cylinder
    # Place the box so it removes roughly the top portion (positive Y side)
    cut_box = (
        cq.Workplane("XY")
        .box(outer_diameter, outer_diameter, width, centered=True)
        .translate((outer_diameter / 2, 0, width / 2))
    )

    result = hollow_cylinder.cut(cut_box)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00995686/gpt_generated.stl")