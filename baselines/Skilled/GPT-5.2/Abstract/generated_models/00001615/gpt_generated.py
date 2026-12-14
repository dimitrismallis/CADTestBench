
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    cyl_d = 40.0
    cyl_h = 60.0

    # Remove a chunk from the top that is ~1/4 of the cylinder's height and diameter
    cut_h = cyl_h * 0.25
    cut_xy = cyl_d * 0.25  # size of cut region in X and Y (approx 1/4 of diameter)

    # --- Base cylinder ---
    base = cq.Workplane("XY").circle(cyl_d / 2.0).extrude(cyl_h)

    # --- Cut a portion out of the top ---
    # Create a rectangular cut pocket near the +X,+Y quadrant on the top face
    # so it removes a "corner" chunk from the top region.
    result = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center((cyl_d / 2.0) - (cut_xy / 2.0), (cyl_d / 2.0) - (cut_xy / 2.0))
        .rect(cut_xy, cut_xy)
        .cutBlind(-cut_h)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00001615/gpt_generated.stl")