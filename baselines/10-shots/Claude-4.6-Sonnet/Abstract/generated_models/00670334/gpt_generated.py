
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 100  # mm
    width = 60    # mm
    height = 10   # mm
    hole_diameter = 20  # mm

    # Create the rectangular box by sketching and extruding
    result = (
        cq.Workplane("XY")
        .rect(length, width)   # Sketch a rectangle
        .extrude(height)       # Extrude to create a 3D box
        .faces(">Z")           # Select the top face
        .workplane()           # Set workplane on top face
        .hole(hole_diameter)   # Add a circular through-hole at the center
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00670334/gpt_generated.stl")