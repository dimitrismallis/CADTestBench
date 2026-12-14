
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    w = 1.30586
    rect_h = 0.616516
    total_h = 1.25576
    tri_h = total_h - rect_h  # height of top isosceles triangle

    cut_base = 0.019678
    cut_h = 0.101205

    thickness = 0.023051

    # Target transform
    rot_deg = -90.0
    target_center = (0.605354, -0.75, 0.0)

    # --- Build 2D profile (pentagon with small corner cutouts) ---
    # Coordinate system: build in XY, with bottom of rectangle at y=0
    # Rectangle corners: (±w/2, 0) to (±w/2, rect_h)
    # Top triangle apex at (0, total_h)
    # Small triangular cutouts at bottom corners:
    #  - left: vertices (-w/2,0), (-w/2+cut_base,0), (-w/2,cut_h)
    #  - right: vertices (w/2,0), (w/2-cut_base,0), (w/2,cut_h)
    xL, xR = -w / 2.0, w / 2.0

    outer_pts = [
        (xL, 0.0),
        (xR, 0.0),
        (xR, rect_h),
        (0.0, total_h),
        (xL, rect_h),
    ]

    left_cut_pts = [
        (xL, 0.0),
        (xL + cut_base, 0.0),
        (xL, cut_h),
    ]

    right_cut_pts = [
        (xR, 0.0),
        (xR - cut_base, 0.0),
        (xR, cut_h),
    ]

    plate = (
        cq.Workplane("XY")
        .polyline(outer_pts).close()
        .polyline(left_cut_pts).close()
        .polyline(right_cut_pts).close()
        .extrude(thickness)
    )

    # --- Rotate about Z, then translate so the solid's center is at target_center ---
    rotated = plate.rotate((0, 0, 0), (0, 0, 1), rot_deg)

    # Compute current center (bounding box center) and translate to target
    bb = rotated.val().BoundingBox()
    current_center = (
        (bb.xmin + bb.xmax) / 2.0,
        (bb.ymin + bb.ymax) / 2.0,
        (bb.zmin + bb.zmax) / 2.0,
    )
    delta = (
        target_center[0] - current_center[0],
        target_center[1] - current_center[1],
        target_center[2] - current_center[2],
    )

    final_result = rotated.translate(delta)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997616/gpt_generated.stl")