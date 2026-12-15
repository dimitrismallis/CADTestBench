
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as given)
    s = 0.32592        # square side length
    h = 0.023387       # extrusion height

    # Build a 2D profile:
    # - Square centered at origin with side length s
    # - A right triangle attached to the "top" edge of the square (y = +s/2)
    #   with right-angle legs both length s.
    #
    # Use points in CCW order to form the union shape (an "irregular rhombus"-like outline).
    half = s / 2.0
    pts = [
        (-half, -half),   # bottom-left of square
        ( half, -half),   # bottom-right
        ( half,  half),   # top-right
        (-half,  half),   # top-left (shared with triangle base)
        (-half,  half + s)  # triangle apex (right angle at top-left corner)
    ]

    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(h)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00672359/gpt_generated.stl")