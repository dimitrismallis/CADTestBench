
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    L = 1.48234
    W = 0.413495
    H = 0.039009

    # Cutout dimensions/placement
    right_len = 0.147465
    right_wid = 0.183609
    right_offset_from_right = 0.115044  # distance from right outer edge to cutout's right edge

    left_len = 0.320737
    left_wid = 0.187173
    left_offset_from_left = 0.101171    # distance from left outer edge to cutout's left edge

    # Compute cutout center X positions (base is centered at origin in XY)
    x_right_edge = +L / 2.0
    x_left_edge  = -L / 2.0

    x_right_center = (x_right_edge - right_offset_from_right) - right_len / 2.0
    x_left_center  = (x_left_edge  + left_offset_from_left)  + left_len  / 2.0

    # Build 2D sketch then extrude
    sketch = (
        cq.Workplane("XY")
        .rect(L, W)
        .rect(right_len, right_wid, centered=True).moveTo(x_right_center, 0).rect(right_len, right_wid)  # ensure placement
    )

    # The above introduces an extra rect; instead, explicitly create base and subtract cutouts:
    base = cq.Workplane("XY").rect(L, W)

    cutouts = (
        cq.Workplane("XY")
        .center(x_right_center, 0).rect(right_len, right_wid)
        .center(x_left_center - x_right_center, 0).rect(left_len, left_wid)  # move relative from previous center
    )

    profile = base.cut(cutouts)

    result = profile.extrude(H)

    # Translate: +X by 0.008832 and +Z by half height to "center vertically"
    result = result.translate((0.008832, 0.0, H / 2.0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00999126/gpt_generated.stl")