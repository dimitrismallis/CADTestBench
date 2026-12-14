
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    length = 1.5
    width = 0.017559
    height = 0.546823

    hole_d = 0.301003
    hole_r = hole_d / 2.0

    # Hole placement relative to edges
    x_from_left = 0.446488
    y_from_top = 0.050167

    # Spacing along length: diameter + additional offset
    extra = 0.050167
    pitch = hole_d + extra

    # Build base plate (centered at origin)
    plate = cq.Workplane("XY").box(length, width, height)

    # Convert edge-referenced coordinates to centered coordinates on the top face workplane
    # On the top face workplane, X runs along length, Y runs along width.
    x0 = -length / 2.0 + x_from_left
    y0 = width / 2.0 - y_from_top

    hole_pts = [(x0 + i * pitch, y0) for i in range(3)]

    result = (
        plate
        .faces(">Z").workplane()
        .pushPoints(hole_pts)
        .hole(hole_d)
        .rotate((0, 0, 0), (0, 0, 1), 180)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00984033/gpt_generated.stl")