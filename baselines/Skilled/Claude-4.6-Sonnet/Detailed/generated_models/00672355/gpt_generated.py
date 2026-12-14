
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    circle_diameter = 0.95
    circle_radius = circle_diameter / 2  # 0.475

    cylinder_height = 0.475

    rect_width = 0.76       # ~4/5 of diameter
    rect_length = 0.7
    rect_height = 0.0275    # ~1/10 of rect_width

    rect_extrude_height = 0.2375  # ~half the cylinder height

    # Step 1: Create the base cylinder
    # Draw a circle with diameter 0.95 and extrude to height 0.475
    result = (
        cq.Workplane("XY")
        .circle(circle_radius)
        .extrude(cylinder_height)
    )

    # Step 2: On the top face of the cylinder, add a thin rectangular protrusion
    # The rectangle is centered on the top surface
    # Width ~0.76, Length ~0.7, extruded height ~0.2375
    result = (
        result
        .faces(">Z")
        .workplane()
        .center(0, 0)
        .rect(rect_width, rect_length)
        .extrude(rect_extrude_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00672355/gpt_generated.stl")