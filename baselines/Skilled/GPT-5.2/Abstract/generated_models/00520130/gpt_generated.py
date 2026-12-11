
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    square_size = 100.0          # side length of the main square
    main_height = 20.0           # extrusion height of the main square (+Z)
    side_width = square_size/5.0 # ~1/5th of square width
    side_height = main_height    # same extrusion extent as the square

    # --- Main body: large square extruded +Z ---
    main = (
        cq.Workplane("XY")
        .rect(square_size, square_size)
        .extrude(main_height)  # goes in +Z
    )

    # --- Side rectangles: attached left and right, extruded in opposite direction (-Z) ---
    # Place their centers at +/- (square_size/2 + side_width/2) so they touch the square sides.
    side_centers = [
        (-(square_size/2 + side_width/2), 0.0),  # left
        ( (square_size/2 + side_width/2), 0.0),  # right
    ]

    sides = (
        cq.Workplane("XY")
        .pushPoints(side_centers)
        .rect(side_width, square_size)
        .extrude(-side_height)  # opposite direction to main (+Z), i.e., -Z
    )

    final_result = main.union(sides)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00520130/gpt_generated.stl")