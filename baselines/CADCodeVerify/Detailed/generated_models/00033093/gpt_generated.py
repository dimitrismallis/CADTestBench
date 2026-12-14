import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Plate dimensions
    length = 1.16102
    width = 0.0729
    height = 1.5

    # Hole parameters
    hole_d = 0.072899
    left_offset = 0.252909  # from left edge
    right_offset = 0.127776 # from right edge
    y_from_top = 0.595655   # from top edge (along length)

    # Calculate hole positions relative to plate center
    # Plate is centered at (0,0,0)
    # X: left edge = -length/2, right edge = +length/2
    # Y: top edge = +width/2, bottom edge = -width/2

    # Both holes are the same distance from the top edge (Y direction)
    hole_y = width/2 - y_from_top

    # Left hole X position (closer to left edge)
    left_hole_x = -length/2 + left_offset
    # Right hole X position (closer to right edge)
    right_hole_x = length/2 - right_offset

    # Create the plate
    plate = cq.Workplane("XY").box(length, width, height)

    # Drill the two holes through the plate (completely through height)
    result = (
        plate
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints([(left_hole_x, hole_y), (right_hole_x, hole_y)])
        .hole(hole_d, height)
    )

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00033093/gpt_generated.stl')