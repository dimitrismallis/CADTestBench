
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 0.70588
    width = 0.40809
    height = 0.22059
    fillet_radius = 0.08

    # Create the box centered at origin
    result = (
        cq.Workplane("XY")
        .box(length, width, height)
        # Select vertical edges (parallel to Z axis) and fillet them
        .edges("|Z")
        .fillet(fillet_radius)
    )

    # The box is already centered at origin by default in CadQuery
    # Translate so that the base is centered at the origin (move down by half height)
    result = result.translate((0, 0, -height / 2))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00004154/gpt_generated.stl")