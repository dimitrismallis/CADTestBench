
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    cylinder_radius = 20.0
    cylinder_height = 40.0

    cylinder_diameter = cylinder_radius * 2  # 40.0

    # Rectangle dimensions
    rect_width  = (4 / 5) * cylinder_diameter   # 32.0  (4/5 of diameter)
    rect_height = (1 / 10) * rect_width          # 3.2   (1/10 of rect width)

    # Extrusion height for the rectangle rib
    rect_extrude_height = cylinder_height / 2    # 20.0

    # --- Build the model ---

    # 1. Create the base cylinder by drawing a circle and extruding it
    result = (
        cq.Workplane("XY")
        .circle(cylinder_radius)
        .extrude(cylinder_height)
    )

    # 2. On the top face of the cylinder, draw the centered rectangle and extrude it
    result = (
        result
        .faces(">Z")           # select the top face
        .workplane()           # set workplane on top face
        .rect(rect_width, rect_height)   # centered rectangle (default centered=True)
        .extrude(rect_extrude_height)    # extrude upward
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00672355/gpt_generated.stl")