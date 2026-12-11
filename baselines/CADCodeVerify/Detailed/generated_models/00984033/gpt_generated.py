import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 1.5
    width = 0.017559
    height = 0.546823
    hole_d = 0.301003
    hole_count = 3
    hole_x0 = 0.446488
    hole_y0 = 0.050167
    hole_spacing = hole_d + 0.050167

    # Create the plate (centered at origin)
    plate = cq.Workplane("XY").box(length, width, height, centered=True)

    # Calculate the X, Y coordinates for the holes (top left corner)
    # Holes aligned along the length (X axis), equally spaced
    hole_centers = [
        (
            -length/2 + hole_x0 + i*hole_spacing,
            width/2 - hole_y0
        )
        for i in range(hole_count)
    ]

    # Cut the holes
    plate = (
        plate
        .faces(">Z")
        .workplane()
        .pushPoints(hole_centers)
        .hole(hole_d)
    )

    # Rotate 180 degrees around Z axis
    plate = plate.rotate((0,0,0), (0,0,1), 180)

    return plate

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00984033/gpt_generated.stl')