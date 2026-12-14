
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    L = 0.75
    W = 0.28043
    H = 0.02045

    cut_L = 0.318403
    cut_W = 0.157741
    cut_offset_y = 0.021963  # +Y offset from the width midpoint

    # --- Base solid (centered on origin) ---
    part = cq.Workplane("XY").box(L, W, H, centered=True)

    # --- Rectangular cut-out (through all) ---
    # Centered in X (length), offset in Y by cut_offset_y, cut through thickness
    part = (
        part
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(0, cut_offset_y)
        .rect(cut_L, cut_W)
        .cutThruAll()
    )

    # --- Rotate entire part -90 degrees about X axis ---
    part = part.rotate((0, 0, 0), (1, 0, 0), -90)

    # --- Re-center after rotation (align properly in 3D space) ---
    # Move bounding-box center to origin
    bb = part.val().BoundingBox()
    cx = 0.5 * (bb.xmin + bb.xmax)
    cy = 0.5 * (bb.ymin + bb.ymax)
    cz = 0.5 * (bb.zmin + bb.zmax)
    final_result = part.translate((-cx, -cy, -cz))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00002298/gpt_generated.stl")