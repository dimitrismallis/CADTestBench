
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as provided) ---
    L = 0.75
    W = 0.28043
    H = 0.02045

    cut_L = 0.318403
    cut_W = 0.157741
    cut_offset_y = 0.021963  # offset above the midpoint of width

    # --- Base solid (centered on origin) ---
    base = cq.Workplane("XY").box(L, W, H, centered=(True, True, True))

    # --- Cut-out placement ---
    # Centered along length => x = 0
    # "Above midpoint of width" => +Y direction from center by cut_offset_y
    part = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(0.0, cut_offset_y)
        .rect(cut_L, cut_W)
        .cutThruAll()
    )

    # --- Rotate entire part by -90 degrees around X axis ---
    part = part.rotate((0, 0, 0), (1, 0, 0), -90)

    # --- Re-center after rotation so it's aligned/centered in 3D space ---
    # Move the shape's bounding box center to the global origin.
    bb = part.val().BoundingBox()
    cx = (bb.xmin + bb.xmax) / 2.0
    cy = (bb.ymin + bb.ymax) / 2.0
    cz = (bb.zmin + bb.zmax) / 2.0
    final_result = part.translate((-cx, -cy, -cz))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00002298/gpt_generated.stl")