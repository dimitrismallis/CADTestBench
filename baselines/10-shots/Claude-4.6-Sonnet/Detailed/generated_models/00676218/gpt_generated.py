
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    outer_size = 1.5
    height = 0.023438
    margin = 0.05625

    # Inner square dimensions
    inner_size = outer_size - 2 * margin  # 1.5 - 0.1125 = 1.3875

    # Create the bottom (larger) square extruded solid
    bottom = (
        cq.Workplane("XY")
        .rect(outer_size, outer_size)
        .extrude(height)
    )

    # Create the top (smaller) square extruded solid, placed on top of the bottom
    top = (
        cq.Workplane("XY")
        .workplane(offset=height)
        .rect(inner_size, inner_size)
        .extrude(height)
    )

    # Combine both solids
    result = bottom.union(top)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00676218/gpt_generated.stl")