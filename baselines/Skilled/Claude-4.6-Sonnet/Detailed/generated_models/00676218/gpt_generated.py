
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_size = 1.5
    height = 0.023438
    margin = 0.05625

    # Inner square dimensions
    inner_size = outer_size - 2 * margin  # 1.5 - 2*0.05625 = 1.3875

    # Create the bottom (outer) square extrusion
    bottom = (
        cq.Workplane("XY")
        .rect(outer_size, outer_size)
        .extrude(height)
    )

    # Create the top (inner) square extrusion, placed on top of the bottom layer
    top = (
        cq.Workplane("XY")
        .workplane(offset=height)  # Start at the top of the bottom layer
        .rect(inner_size, inner_size)
        .extrude(height)
    )

    # Combine both parts
    final_result = bottom.union(top)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00676218/gpt_generated.stl")