
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base rectangle
    base_L = 0.75
    base_W = 0.75
    H = 0.00195

    # Second (smaller) rectangle
    small_L = 0.281257
    small_W = 0.0625

    # Model the rectangles in the XY plane and extrude in +Z
    # Base centered at origin: spans x = [-base_L/2, +base_L/2], y = [-base_W/2, +base_W/2]
    base = cq.Workplane("XY").box(base_L, base_W, H, centered=True)

    # Place the small rectangle so its left edge touches the base's right edge (x = +base_L/2)
    # and its bottom edge starts halfway up the base's height in Y:
    # base bottom y = -base_W/2, halfway up => y = -base_W/2 + base_W/2 = 0
    # so the small rectangle's center y is at small_W/2.
    small_center_x = (base_L / 2.0) + (small_L / 2.0)
    small_center_y = (small_W / 2.0)

    small = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(small_center_x, small_center_y, 0))
        .box(small_L, small_W, H, centered=True)
    )

    final_result = base.union(small)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00000960/gpt_generated.stl")