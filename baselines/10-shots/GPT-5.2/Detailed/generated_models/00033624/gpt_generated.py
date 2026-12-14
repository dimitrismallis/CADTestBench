
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    length = 0.21429
    width = 0.75
    height = 0.21429

    hole_d = 0.05371
    edge_to_center = 0.048699  # padding from end edges (along length) to hole centers

    # Hole center positions along the length (X axis), symmetric about origin
    x_pos = (length / 2.0) - edge_to_center
    hole_pts = [(x_pos, 0.0), (-x_pos, 0.0)]

    result = (
        cq.Workplane("XY")
        .box(length, width, height)  # centered at origin
        .faces(">Z").workplane()
        .pushPoints(hole_pts)
        .hole(hole_d)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00033624/gpt_generated.stl")