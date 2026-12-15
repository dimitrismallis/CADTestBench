
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions for the rectangular base
    rect_width = 100
    rect_length = 60
    rect_height = 10

    # Dimensions for the hollow cylinder
    outer_radius = 15
    inner_radius = 10
    cylinder_height = 30

    # Create the extruded rectangle (base)
    base = (
        cq.Workplane("XY")
        .rect(rect_width, rect_length)
        .extrude(rect_height)
    )

    # Create the hollow cylinder centered on top of the base
    hollow_cylinder = (
        cq.Workplane("XY")
        .workplane(offset=rect_height)   # Start from the top face of the base
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(cylinder_height)
    )

    # Combine the base and the hollow cylinder
    result = base.union(hollow_cylinder)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00521895/gpt_generated.stl")