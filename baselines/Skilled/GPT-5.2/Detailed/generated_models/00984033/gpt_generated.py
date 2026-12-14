
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 1.5
    width  = 0.017559
    height = 0.546823

    hole_d = 0.301003
    hole_r = hole_d / 2.0

    # Hole placement relative to edges
    x_from_left = 0.446488
    y_from_top  = 0.050167

    # Spacing along length: diameter + additional offset
    extra = 0.050167
    pitch = hole_d + extra

    # Convert edge-based coordinates to centered workplane coordinates
    # Box is centered at origin by default: x in [-L/2, +L/2], y in [-W/2, +W/2]
    x0 = -length / 2.0 + x_from_left
    y0 =  width / 2.0 - y_from_top

    hole_pts = [(x0 + i * pitch, y0) for i in range(3)]

    # --- Model ---
    plate = cq.Workplane("XY").box(length, width, height, centered=True)

    plate_with_holes = (
        plate
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints(hole_pts)
        .hole(hole_d)
    )

    # Rotate 180 degrees about Z axis
    final_result = plate_with_holes.rotate((0, 0, 0), (0, 0, 1), 180)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00984033/gpt_generated.stl")