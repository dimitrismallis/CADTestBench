
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # ── Parameters ──────────────────────────────────────────────────────────────
    # Bucket (irregular rhombus / parallelogram)
    b_w   = 80.0   # width  (X)
    b_h   = 40.0   # height (Y) – the "depth" of the bucket face
    b_t   = 30.0   # extrusion thickness (Z)
    skew  = 20.0   # horizontal skew of the top edge → makes it irregular

    # Arm (rectangular prism attached to the top-center edge of the bucket)
    arm_w = 12.0   # width  (X)
    arm_h = 10.0   # height (Y)
    arm_l = 120.0  # length (Z – along the arm)

    # ── 1. Bucket – irregular rhombus profile ───────────────────────────────────
    # Vertices (counter-clockwise in XY plane):
    #   BL = (0, 0)
    #   BR = (b_w, 0)
    #   TR = (b_w + skew, b_h)
    #   TL = (skew, b_h)
    pts = [
        (0,         0   ),
        (b_w,       0   ),
        (b_w+skew,  b_h ),
        (skew,      b_h ),
    ]

    bucket = (
        cq.Workplane("XY")
        .moveTo(*pts[0])
        .lineTo(*pts[1])
        .lineTo(*pts[2])
        .lineTo(*pts[3])
        .close()
        .extrude(b_t)
    )

    # ── 2. Arm – rectangular prism ───────────────────────────────────────────────
    # The top edge of the bucket runs from (skew, b_h, 0) to (b_w+skew, b_h, 0).
    # Its midpoint in X is:  skew + b_w/2
    # We centre the arm on that midpoint.
    top_edge_mid_x = skew + b_w / 2.0   # = 60.0 with default values
    top_edge_y     = b_h                 # = 40.0

    # The arm is built on the XZ plane so it extends in +Z (away from the bucket).
    # We place its workplane origin at the midpoint of the top edge, at z = b_t/2
    # so the arm is centred on the bucket thickness.
    arm_origin = (top_edge_mid_x, top_edge_y, b_t / 2.0)

    arm = (
        cq.Workplane(
            cq.Plane(
                origin  = arm_origin,
                xDir    = (1, 0, 0),   # arm width along X
                normal  = (0, -1, 0),  # arm grows in -Y (away from bucket face)
            )
        )
        # rect is centred → arm_w/2 each side of mid_x, arm_h/2 each side of z-centre
        .rect(arm_w, arm_h)
        .extrude(arm_l)
    )

    # ── 3. Combine ───────────────────────────────────────────────────────────────
    final_result = bucket.union(arm)

    # ── 4. Light finishing ───────────────────────────────────────────────────────
    # Fillet the long edges of the arm for a more realistic look
    try:
        final_result = final_result.edges("|Y").fillet(1.5)
    except Exception:
        pass  # skip if topology prevents it

    return final_result


final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00999374/gpt_generated.stl")