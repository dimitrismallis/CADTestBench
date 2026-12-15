
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    L = 0.5
    W_base = 0.75
    W_top = 0.35
    H1 = 0.15
    H2 = 0.15
    hole_d = 0.2

    # Build base block: centered in XY, sitting on Z=0
    base = cq.Workplane("XY").box(L, W_base, H1, centered=(True, True, False))

    # Top block: same length, reduced width, located at one end along +Y of the base
    # Positioned so its +Y edge aligns with the base +Y edge (i.e., "at one end")
    y_offset = (W_base - W_top) / 2.0
    top = (
        cq.Workplane("XY")
        .transformed(offset=(0, y_offset, H1))
        .box(L, W_top, H2, centered=(True, True, False))
    )

    model = base.union(top)

    # Hole through the center of the upper block (in XY), passing through entire model
    # Center of upper block in XY is at (0, y_offset)
    model = (
        model.faces(">Z")
        .workplane()
        .center(0, y_offset)
        .hole(hole_d)
    )

    # Move model so its geometric center (bounding-box center) is at the origin
    bb = model.val().BoundingBox()
    cx = (bb.xmin + bb.xmax) / 2.0
    cy = (bb.ymin + bb.ymax) / 2.0
    cz = (bb.zmin + bb.zmax) / 2.0
    final_result = model.translate((-cx, -cy, -cz))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00998843/gpt_generated.stl")