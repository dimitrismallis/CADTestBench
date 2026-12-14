
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    rect_len = 80.0   # longer side (X)
    rect_wid = 40.0   # shorter side (Y)
    rect_h   = 20.0   # extrusion height (Z)

    cut_r    = 15.0   # radius of semicircular cutout
    cut_depth = 12.0  # depth of negative extrusion (down from top face)

    # --- Base solid: sketch rectangle then extrude ---
    base = (
        cq.Workplane("XY")
        .rect(rect_len, rect_wid)
        .extrude(rect_h)
    )

    # --- Semi-circular cutout on the top face ---
    # Place the semicircle so its flat edge (diameter) lies on the longer side of the rectangle.
    # Here, we put the diameter along the top long edge (Y = +rect_wid/2), centered in X.
    cut = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(0, rect_wid / 2.0)                 # move to the long edge
        .moveTo(-cut_r, 0)                         # start at left end of diameter
        .lineTo(cut_r, 0)                          # draw diameter (flat edge)
        .radiusArc((-cut_r, 0), cut_r)             # arc back to start -> semicircle
        .close()
        .cutBlind(-cut_depth)                      # negative extrusion (cut downwards)
    )

    final_result = cut
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00995759/gpt_generated.stl")