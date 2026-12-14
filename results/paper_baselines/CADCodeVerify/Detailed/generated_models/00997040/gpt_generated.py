import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    rect_length = 0.75
    rect_width = 0.042
    rect_height = 0.0018  # thin rectangle height

    square1_side = 0.021  # first square (half the width)
    square2_side = 0.0192 # second, slightly smaller square

    extrude_depth = 0.84  # 20x the width

    # Rectangle base: bottom left at (0,0), top right at (rect_length, rect_height)
    # Center of rectangle in X: rect_length/2

    # First square (bottom square above rectangle):
    # - Bottom left at (rect_length/2, rect_height)
    # - Bottom right at (rect_length/2 + square1_side, rect_height)
    # - Top right at (rect_length/2 + square1_side, rect_height + square1_side)
    # - Top left at (rect_length/2, rect_height + square1_side)

    # Second square (top square above rectangle):
    # - Bottom left at (rect_length/2, rect_height + square1_side)
    # - Bottom right at (rect_length/2 + square2_side, rect_height + square1_side)
    # - Top right at (rect_length/2 + square2_side, rect_height + square1_side + square2_side)
    # - Top left at (rect_length/2, rect_height + square1_side + square2_side)

    pts = [
        (0, 0),  # bottom left of rectangle
        (rect_length, 0),  # bottom right of rectangle
        (rect_length, rect_height),  # top right of rectangle
        (rect_length/2 + square1_side, rect_height),  # bottom right of first square
        (rect_length/2 + square1_side, rect_height + square1_side),  # top right of first square
        (rect_length/2 + square2_side, rect_height + square1_side),  # bottom right of second square
        (rect_length/2 + square2_side, rect_height + square1_side + square2_side),  # top right of second square
        (rect_length/2, rect_height + square1_side + square2_side),  # top left of second square
        (rect_length/2, rect_height + square1_side),  # bottom left of second square (also top left of first square)
        (rect_length/2, rect_height),  # bottom left of first square (center top of rectangle)
        (0, rect_height),  # top left of rectangle
        (0, 0)  # close the profile
    ]

    # Remove duplicate consecutive points for a clean wire
    cleaned_pts = [pts[0]]
    for pt in pts[1:]:
        if pt != cleaned_pts[-1]:
            cleaned_pts.append(pt)

    # Create the profile and extrude
    result = (
        cq.Workplane("XY")
        .polyline(cleaned_pts)
        .close()
        .extrude(extrude_depth)
    )
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997040/gpt_generated.stl')