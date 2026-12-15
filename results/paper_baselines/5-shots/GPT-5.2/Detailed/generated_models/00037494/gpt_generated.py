
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    outer_size = 0.23077
    inside_padding = 0.023077
    inner_size = outer_size - 2.0 * inside_padding  # 0.18462
    length_y = 0.75

    # Create outer solid by sketching on the XZ plane and extruding along +Y
    outer = (
        cq.Workplane("XZ")
        .rect(outer_size, outer_size, centered=True)
        .extrude(length_y)  # extrudes normal to XZ plane, i.e., along +Y
    )

    # Cut inner void by sketching the smaller square on the same XZ plane and extruding along -Y
    result = (
        outer
        .faces("<Y").workplane()  # place workplane on the Y=0 face for a clean cut start
        .rect(inner_size, inner_size, centered=True)
        .cutBlind(-length_y)  # negative along Y to cut through the full length
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00037494/gpt_generated.stl")