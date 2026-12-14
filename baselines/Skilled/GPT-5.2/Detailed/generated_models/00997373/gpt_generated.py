
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 1.5
    width = 0.016304
    height = 1.22283

    hole_d = 0.130435
    hole_r = hole_d / 2.0

    # Hole layout
    first_hole_from_left = 0.433378
    hole_pitch = 0.195652
    hole_count = 3

    # "Towards one side" along the height direction (Y in the top workplane):
    # place the holes near the +Y edge, but keep them fully inside the face.
    y_edge_clearance = 0.02  # small margin
    y_pos = (height / 2.0) - hole_r - y_edge_clearance

    # Convert "from left edge" to workplane X coordinate (box is centered at origin)
    x_left_edge = -length / 2.0
    x0 = x_left_edge + first_hole_from_left
    xs = [x0 + i * hole_pitch for i in range(hole_count)]

    # --- Model ---
    base = cq.Workplane("XY").box(length, width, height, centered=True)

    # Holes go through the width (Y direction), centered in width automatically by using the top face workplane.
    # On the top face workplane: X corresponds to length, Y corresponds to height, and the normal is along width.
    result = (
        base
        .faces(">Y").workplane(centerOption="CenterOfMass")
        .pushPoints([(x, y_pos) for x in xs])
        .hole(hole_d)  # through-all by default
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997373/gpt_generated.stl")