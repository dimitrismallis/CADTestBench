
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Cylinder parameters
    cylinder_radius = 20.0       # mm
    cylinder_diameter = cylinder_radius * 2  # 40mm
    cylinder_height = 30.0       # mm

    # Rectangle parameters
    rect_width = (4.0 / 5.0) * cylinder_diameter   # 4/5th of diameter = 32mm
    rect_height = rect_width / 10.0                 # 1/10th of width = 3.2mm
    rect_extrude = cylinder_height / 2.0            # half the cylinder height = 15mm

    # Create the base cylinder
    cylinder = (
        cq.Workplane("XY")
        .circle(cylinder_radius)
        .extrude(cylinder_height)
    )

    # On the top face, draw the thin centered rectangle and extrude it upward
    result = (
        cylinder
        .faces(">Z").workplane()
        .rect(rect_width, rect_height)
        .extrude(rect_extrude)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00672355/gpt_generated.stl")