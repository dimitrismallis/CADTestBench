
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base block dimensions
    length = 1.5   # X
    width  = 1.2   # Y
    height = 0.15  # Z

    # Hole sizes
    d_center = 0.675
    d_small  = 0.1968

    # Small-hole placement: "spaced 0.033 units from the edges of the rectangle"
    edge_offset = 0.033
    r_small = d_small / 2.0
    x_small = (length / 2.0) - edge_offset - r_small  # center position from origin along X
    y_small = 0.0

    result = (
        cq.Workplane("XY")
        .box(length, width, height)  # centered at origin
        .faces(">Z").workplane()
        # Cut the center hole and the two side holes through the full height
        .hole(d_center)
        .pushPoints([(-x_small, y_small), (x_small, y_small)])
        .hole(d_small)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00034239/gpt_generated.stl")