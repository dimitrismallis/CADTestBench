
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    square_side = 40.0
    thickness = 10.0

    # Semi-circle radius chosen so its diameter matches the square width
    r = square_side / 2.0

    # Build a 2D profile: square + semicircle on top (flat side attached to square top)
    profile = (
        cq.Workplane("XY")
        # Square centered at origin
        .rect(square_side, square_side)
        # Add a full circle whose center is on the square's top edge;
        # union with the square yields a "square + semicircle" outline.
        .union(
            cq.Workplane("XY")
            .center(0, square_side / 2.0)
            .circle(r)
        )
    )

    # Extrude the combined sketch
    final_result = profile.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00984488/gpt_generated.stl")