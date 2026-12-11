
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    length = 1.5
    width = 0.004152
    height = 0.720946
    fillet_r = 0.077855

    # Create rectangular solid
    result = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # Fillet the 4 long edges running along the length (X direction)
    # These are edges parallel to X (i.e., along the length).
    result = result.edges("|X").fillet(fillet_r)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00681463/gpt_generated.stl")