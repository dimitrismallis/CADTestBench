
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rectangle dimensions
    width = 100   # mm
    height = 60   # mm
    thickness = 5 # mm

    # Hole dimensions
    hole_diameter = 30  # mm

    result = (
        cq.Workplane("XY")
        .box(width, height, thickness)          # Create the rectangular plate
        .faces(">Z").workplane()                # Select the top face
        .hole(hole_diameter)                    # Create a circular through-hole in the center
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00000633/gpt_generated.stl")