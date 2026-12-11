
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 1.5
    width = 1.2
    height = 0.15

    d_center = 0.675
    d_small = 0.1968
    edge_offset = 0.033  # distance from left/right edges to the small-hole centerlines

    # Small hole X positions measured from rectangle center:
    # left edge is at -length/2, right edge at +length/2
    x_left = -length / 2 + edge_offset
    x_right = length / 2 - edge_offset

    # --- Base block ---
    part = cq.Workplane("XY").box(length, width, height, centered=True)

    # --- Holes (cut through all) ---
    part = (
        part.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .pushPoints([(0.0, 0.0), (x_left, 0.0), (x_right, 0.0)])
        .hole(d_center)  # first point uses this diameter, so do center hole separately below
    )

    # The above would apply the same diameter to all points; do them as separate operations:
    part = cq.Workplane("XY").box(length, width, height, centered=True)
    part = (
        part.faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(d_center / 2).cutThruAll()
        .pushPoints([(x_left, 0.0), (x_right, 0.0)])
        .circle(d_small / 2).cutThruAll()
    )

    final_result = part
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00034239/gpt_generated.stl")