
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    outer_side = 40.0      # outer square side length
    wall = 3.0             # wall thickness
    length_y = 80.0        # extrusion length along +Y

    inner_side = outer_side - 2.0 * wall
    if inner_side <= 0:
        raise ValueError("Wall thickness too large for the given outer_side.")

    # Create outer solid by sketching on the XZ plane and extruding along +Y
    outer = (
        cq.Workplane("XZ")
        .rect(outer_side, outer_side)
        .extrude(length_y)  # extrudes normal to XZ plane => along +Y
    )

    # Create inner cut by sketching a smaller square on the same XZ plane (same center)
    # and extruding negatively along Y to cut through the outer extrusion.
    # Make the cut longer than the solid to guarantee a through cut.
    cut_depth = length_y + 2.0
    result = (
        outer
        .faces("<Y").workplane()  # place sketch on the -Y face so negative extrude goes through the body
        .rect(inner_side, inner_side)
        .cutBlind(-cut_depth)     # negative along Y
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00037494/gpt_generated.stl")