
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_length = 0.120604  # long side of rectangle
    rect_width = 0.051687   # short side of rectangle
    trap_base = rect_width  # base of trapezoid = short side of rectangle
    extrude_height = 0.75

    # For an isosceles trapezoid, we need to define the top width and height
    # Let's make the trapezoid with a reasonable proportion
    # Top width (shorter parallel side) = half of base
    trap_top = trap_base * 0.5
    trap_height = trap_base * 0.75  # height of trapezoid

    # We'll build the combined 2D profile in the XY plane, then extrude in Z
    # Rectangle: from x=0 to x=rect_length, y=0 to y=rect_width
    # Trapezoid: attached to the right short edge (x=rect_length), 
    #            base from y=0 to y=rect_width (= trap_base)
    #            extends further in +x direction

    # Combined profile vertices (going around counterclockwise):
    # Rectangle corners:
    #   (0, 0), (rect_length, 0), (rect_length, rect_width), (0, rect_width)
    # Trapezoid attached to right edge (x=rect_length):
    #   base: (rect_length, 0) to (rect_length, rect_width)
    #   top (isosceles, centered on base): 
    #     offset = (trap_base - trap_top) / 2
    #     top corners: (rect_length + trap_height, offset) and (rect_length + trap_height, rect_width - offset)

    offset = (trap_base - trap_top) / 2.0

    # Combined polygon vertices (counterclockwise)
    pts = [
        (0, 0),
        (rect_length, 0),
        (rect_length + trap_height, offset),
        (rect_length + trap_height, rect_width - offset),
        (rect_length, rect_width),
        (0, rect_width),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670457/gpt_generated.stl")