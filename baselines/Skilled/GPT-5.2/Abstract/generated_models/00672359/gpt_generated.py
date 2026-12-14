
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    square_side = 30.0      # side length of the square (and the triangle's right-angle legs)
    extrude_h   = 4.0       # "small amount" extrusion height

    s = square_side

    # Build a single closed 2D profile:
    # - Square centered at origin: corners at (+/-s/2, +/-s/2)
    # - Right triangle attached to the top edge of the square (y = +s/2)
    #   with one leg coincident with the square's top edge (length s),
    #   and the other leg going upward (length s).
    #
    # Outline points (counter-clockwise):
    #   A (-s/2, -s/2)
    #   B ( s/2, -s/2)
    #   C ( s/2,  s/2)   top-right of square
    #   D (-s/2,  s/2)   top-left of square
    #   E (-s/2, 3s/2)   triangle apex (right angle at D, legs along +X and +Y)
    profile = (
        cq.Workplane("XY")
        .moveTo(-s/2, -s/2)
        .lineTo( s/2, -s/2)
        .lineTo( s/2,  s/2)
        .lineTo(-s/2,  s/2)
        .lineTo(-s/2,  3*s/2)
        .close()
    )

    final_result = profile.extrude(extrude_h)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00672359/gpt_generated.stl")