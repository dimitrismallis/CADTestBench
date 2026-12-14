
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangle dimensions
    width = 80
    height = 50
    thickness = 5

    # Corner cutout dimensions
    cutout_w = 10
    cutout_h = 10

    # Build the profile as a closed wire using a series of lines
    # Starting from bottom-left corner going clockwise
    # Bottom-left corner cutout removes a rectangle of (cutout_w x cutout_h)
    # Bottom-right corner cutout removes a rectangle of (cutout_w x cutout_h)

    # Vertices of the profile (starting bottom-left, going counter-clockwise):
    # (0, cutout_h) -> up the left side
    # (0, height)   -> top-left
    # (width, height) -> top-right
    # (width, cutout_h) -> down the right side
    # (width - cutout_w, cutout_h) -> bottom-right cutout inner corner
    # (width - cutout_w, 0) -> bottom-right cutout bottom
    # (cutout_w, 0) -> bottom between cutouts
    # (cutout_w, cutout_h) -> bottom-left cutout inner corner
    # back to (0, cutout_h)

    pts = [
        (0,              cutout_h),
        (0,              height),
        (width,          height),
        (width,          cutout_h),
        (width - cutout_w, cutout_h),
        (width - cutout_w, 0),
        (cutout_w,       0),
        (cutout_w,       cutout_h),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(thickness)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00984234/gpt_generated.stl")