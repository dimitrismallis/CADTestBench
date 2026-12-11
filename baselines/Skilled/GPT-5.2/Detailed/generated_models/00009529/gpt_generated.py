
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    rect_L = 1.5
    rect_W = 0.55102
    rect_H = 0.08347

    # Right square (given)
    sqR = 0.438776
    hR = 0.280162

    # Left square (given)
    sqL = 0.331633
    hL = 0.127551

    # --- Constraint checks from prompt ---
    # "surface area of the square on the left is 75% smaller than the square on the right"
    # i.e. A_left = 0.25 * A_right
    A_R = sqR * sqR
    A_L = sqL * sqL
    target_A_L = 0.25 * A_R

    # "larger square on the right is also extruded by twice the amount of the smaller square on the left"
    target_hR = 2.0 * hL

    # If the provided dimensions don't satisfy constraints, adjust the LEFT square size and LEFT height
    # to satisfy both constraints while keeping the right square as specified.
    # (This keeps the model consistent with the "ensure" requirements.)
    if not math.isclose(A_L, target_A_L, rel_tol=1e-6, abs_tol=1e-9):
        sqL = math.sqrt(target_A_L)
        hL = hR / 2.0  # keep right height fixed, enforce "twice" relationship

    if not math.isclose(hR, target_hR, rel_tol=1e-6, abs_tol=1e-9):
        # Enforce the "twice" relationship by adjusting left height (keeping right fixed)
        hL = hR / 2.0

    # --- Build base rectangle (centered on origin) ---
    base = cq.Workplane("XY").rect(rect_L, rect_W).extrude(rect_H)

    # --- Place squares so they are connected to left/right edges of the rectangle ---
    # Base rectangle spans x in [-rect_L/2, +rect_L/2]
    # A centered square of side s spans x in [cx - s/2, cx + s/2]
    # To make it touch the right edge at x=+rect_L/2: cx = rect_L/2 + s/2
    # To make it touch the left edge at x=-rect_L/2: cx = -rect_L/2 - s/2
    cx_right = rect_L / 2.0 + sqR / 2.0
    cx_left  = -rect_L / 2.0 - sqL / 2.0

    right_sq = (
        cq.Workplane("XY")
        .center(cx_right, 0)
        .rect(sqR, sqR)
        .extrude(hR)
    )

    left_sq = (
        cq.Workplane("XY")
        .center(cx_left, 0)
        .rect(sqL, sqL)
        .extrude(hL)
    )

    final_result = base.union(right_sq).union(left_sq)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00009529/gpt_generated.stl")