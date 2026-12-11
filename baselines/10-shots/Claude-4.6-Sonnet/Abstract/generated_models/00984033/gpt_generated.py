
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Plate dimensions
    plate_length = 200  # mm (long dimension along X)
    plate_width  = 100  # mm (wide dimension along Y)
    plate_thick  =   5  # mm

    # Hole parameters
    hole_diameter = 8   # mm  (much smaller than the plate)
    hole_radius   = hole_diameter / 2

    # Margin from the top-left corner
    margin_x = 20  # distance from left edge to first hole centre
    margin_y = 20  # distance from top edge to hole centres

    # Spacing between hole centres along the length (X direction)
    hole_spacing = 20  # mm

    # The plate is centred on the origin, so:
    #   left  edge  X = -plate_length / 2
    #   top   edge  Y =  plate_width  / 2
    left_edge = -plate_length / 2
    top_edge  =  plate_width  / 2

    # Compute hole centres (near top-left, spaced along X)
    hole_y = top_edge - margin_y                  # same Y for all three
    hole_x1 = left_edge + margin_x                # first hole
    hole_x2 = hole_x1 + hole_spacing              # second hole
    hole_x3 = hole_x2 + hole_spacing              # third hole

    hole_positions = [
        (hole_x1, hole_y),
        (hole_x2, hole_y),
        (hole_x3, hole_y),
    ]

    # Build the plate and punch the three holes
    result = (
        cq.Workplane("XY")
        .box(plate_length, plate_width, plate_thick)          # rectangular plate
        .faces(">Z").workplane()                              # work on top face
        .pushPoints(hole_positions)                           # place all three centres
        .hole(hole_diameter)                                  # cut through-holes
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00984033/gpt_generated.stl")