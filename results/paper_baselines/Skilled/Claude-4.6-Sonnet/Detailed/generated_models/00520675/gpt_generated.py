
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    height = 0.6
    diameter = 1.5
    radius = diameter / 2
    shell_thickness = 0.075

    # Create the cylinder centered at origin by default (centered=True means center in all axes)
    # We want the base at origin, so center only in X and Y, not Z
    cylinder = (
        cq.Workplane("XY")
        .cylinder(height, radius)
    )

    # Shell the cylinder inward from the top face
    # shell() with a negative value shells inward; we select the top face to open it
    shelled = (
        cylinder
        .faces(">Z")
        .shell(-shell_thickness)
    )

    # The cylinder() primitive is centered at origin by default (center of mass at origin)
    # So the base is at Z = -height/2. We need to translate up by height/2 so base is at Z=0.
    final_result = shelled.translate((0, 0, height / 2))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00520675/gpt_generated.stl")