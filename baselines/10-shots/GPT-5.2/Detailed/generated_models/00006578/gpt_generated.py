
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    length = 1.5
    width = 1.02857
    height = 0.17143

    # Hole specs
    hole_d = 0.095635
    inset_x = 0.263507  # inset along length (X direction)
    inset_y = 0.219429  # inset along width  (Y direction)

    # Build base prism and add four corner-inset through holes from the top face
    final_result = (
        cq.Workplane("XY")
        .box(length, width, height, centered=True)
        .faces(">Z").workplane()
        # Construction rectangle defines hole center locations:
        # centers at (±(L/2-inset_x), ±(W/2-inset_y))
        .rect(length - 2 * inset_x, width - 2 * inset_y, forConstruction=True)
        .vertices()
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00006578/gpt_generated.stl")