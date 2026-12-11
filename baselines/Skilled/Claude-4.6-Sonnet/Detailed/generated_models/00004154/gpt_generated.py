
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 0.70588
    width  = 0.40809
    height = 0.22059
    fillet_radius = 0.08

    # Create the box centered at origin (default behavior)
    # Then fillet only the vertical edges (parallel to Z axis)
    result = (
        cq.Workplane("XY")
        .box(length, width, height, centered=True)
        .edges("|Z")
        .fillet(fillet_radius)
    )

    # The box is already centered at origin by default (centered=True),
    # so the base is at Z = -height/2. Translate up so base is at Z=0.
    result = result.translate((0, 0, height / 2))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00004154/gpt_generated.stl")