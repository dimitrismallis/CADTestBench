
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base plate dimensions
    plate_len = 0.03547      # X
    plate_wid = 1.27689      # Y
    plate_h   = 0.14188      # Z

    # Hole (cutout) rectangle dimensions
    hole_len = 0.03547       # X (same as plate length)
    hole_wid = 0.5677508     # Y
    hole_h   = 0.094585      # cut depth (negative extrusion)

    # Requested padding between the two holes (gap between their inner edges)
    pad_between = 0.047292

    # Compute symmetric center positions in Y so that:
    # gap between rectangles = pad_between
    y_center_offset = (pad_between / 2.0) + (hole_wid / 2.0)

    # Build base plate
    base = (
        cq.Workplane("XY")
        .box(plate_len, plate_wid, plate_h, centered=True)
    )

    # Cut two symmetric rectangular pockets from the top face
    # Use centered rectangles, then extrude downward (negative).
    cut = (
        base
        .faces(">Z").workplane()
        .pushPoints([(0.0, +y_center_offset), (0.0, -y_center_offset)])
        .rect(hole_len, hole_wid, centered=True)
        .cutBlind(-hole_h)
    )

    # Translate final part:
    # - centered with an offset of 0.111555 in Y
    # - centered in Z based on plate height => keep centered about Z=0
    result = cut.translate((0.0, 0.111555, 0.0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00521437/gpt_generated.stl")