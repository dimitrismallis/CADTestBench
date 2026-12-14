
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base rectangle (centered on origin)
    rect_L = 1.5
    rect_W = 0.55102
    rect_H = 0.08347

    # Squares (as given)
    right_sq = 0.438776
    right_H = 0.280162

    left_sq = 0.331633
    left_H = 0.127551

    # --- Constraint enforcement (per prompt) ---
    # 1) Left square surface area is 75% smaller than right square => A_left = 0.25 * A_right
    #    This implies left_side = right_side * 0.5
    enforced_left_sq = right_sq * 0.5

    # 2) Right square extrusion is twice left square extrusion => right_H = 2 * left_H
    enforced_left_H = right_H / 2.0

    # Use enforced values to satisfy constraints (even if they differ from the provided left values)
    left_sq_used = enforced_left_sq
    left_H_used = enforced_left_H

    # Positions: connect squares to left/right edges of the rectangle (tangent/flush in X)
    # Rectangle spans x in [-rect_L/2, +rect_L/2]
    # Place each square so its inner edge coincides with rectangle edge:
    x_right = rect_L / 2.0 + right_sq / 2.0
    x_left  = -rect_L / 2.0 - left_sq_used / 2.0

    base = cq.Workplane("XY").box(rect_L, rect_W, rect_H)

    right_block = (
        cq.Workplane("XY")
        .center(x_right, 0)
        .box(right_sq, right_sq, right_H)
    )

    left_block = (
        cq.Workplane("XY")
        .center(x_left, 0)
        .box(left_sq_used, left_sq_used, left_H_used)
    )

    final_result = base.union(right_block).union(left_block)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00009529/gpt_generated.stl")