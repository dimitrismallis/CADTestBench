
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    base_len = 0.5
    base_wid = 0.75
    base_h   = 0.15

    top_len = 0.5
    top_wid = 0.35
    top_h   = 0.15

    hole_d = 0.2

    # Place base so that its bottom is at Z=0 (easier to build "on top"),
    # then we'll translate the final solid so its bounding-box center is at origin.
    base = cq.Workplane("XY").box(base_len, base_wid, base_h, centered=(True, True, False))

    # Second tier: same length, reduced width, positioned at one end along +Y.
    # Since both are centered in X, we only offset in Y.
    y_offset = (base_wid - top_wid) / 2.0  # puts top block flush with +Y end of base

    tiered = (
        base
        .faces(">Z").workplane()
        .center(0, y_offset)
        .rect(top_len, top_wid)
        .extrude(top_h, combine=True)
    )

    # Hole through center of the upper block (and through the whole part)
    tiered = (
        tiered
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .hole(hole_d)
    )

    # Translate so geometric center (use bounding box center) is at origin
    solid = tiered.val()
    bb = solid.BoundingBox()
    center = cq.Vector(
        (bb.xmin + bb.xmax) / 2.0,
        (bb.ymin + bb.ymax) / 2.0,
        (bb.zmin + bb.zmax) / 2.0
    )
    final_result = tiered.translate((-center.x, -center.y, -center.z))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00998843/gpt_generated.stl")