
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 1.0
    width = 0.75
    height = 0.75
    cylinder_diameter = 0.5
    cylinder_radius = cylinder_diameter / 2
    wall_thickness = 0.05  # thickness of the hollow cylinder wall

    # Create the rectangular prism (box)
    box = cq.Workplane("XY").box(length, width, height)

    # Create the outer cylinder centered on the box
    outer_cylinder = (
        cq.Workplane("XY")
        .cylinder(height, cylinder_radius)
    )

    # Create the inner cylinder (hole) to make it hollow
    inner_radius = cylinder_radius - wall_thickness
    inner_cylinder = (
        cq.Workplane("XY")
        .cylinder(height, inner_radius)
    )

    # Make the hollow cylinder by subtracting inner from outer
    hollow_cylinder = outer_cylinder.cut(inner_cylinder)

    # Union the box and the hollow cylinder
    final_result = box.union(hollow_cylinder)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00521895/gpt_generated.stl")