import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    rect_width = 20.0
    rect_height = rect_width / 40.0  # Thinner rectangle (height much smaller than width)
    square1_side = rect_width / 2.0
    square2_side = square1_side * 0.6  # Visibly smaller than square1
    extrusion_depth = rect_width * 20.0

    # Rectangle base: bottom left at (0,0), top right at (rect_width, rect_height)
    # Square1: bottom right at (rect_width, rect_height), bottom left at (rect_width - square1_side, rect_height)
    # Square2: bottom right at (rect_width, rect_height + square1_side), bottom left at (rect_width - square2_side, rect_height + square1_side)

    # Define points for the closed profile (start at bottom left of rectangle, go CCW)
    pts = [
        (0, 0),  # bottom left of rectangle
        (rect_width, 0),  # bottom right of rectangle
        (rect_width, rect_height),  # top right of rectangle (also bottom right of square1)
        (rect_width, rect_height + square1_side),  # top right of square1 (also bottom right of square2)
        (rect_width, rect_height + square1_side + square2_side),  # top right of square2
        (rect_width - square2_side, rect_height + square1_side + square2_side),  # top left of square2
        (rect_width - square2_side, rect_height + square1_side),  # bottom left of square2
        (rect_width - square1_side, rect_height + square1_side),  # top left of square1
        (rect_width - square1_side, rect_height),  # bottom left of square1 (also center of rectangle top)
        (0, rect_height),  # top left of rectangle
        (0, 0)  # close the profile
    ]

    profile = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrusion_depth)
    )

    return profile

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997040/gpt_generated.stl')