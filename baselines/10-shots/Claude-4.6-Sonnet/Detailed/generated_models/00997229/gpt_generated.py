
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Wrench dimensions
    length = 0.848067
    width = 0.197368
    thickness = 0.05  # extrusion thickness

    # Circle diameters at each end
    small_circle_dia = 0.157782  # Wait, this is SMALLER than width - re-read
    large_circle_dia = 0.196626  # slightly larger than width

    small_circle_r = small_circle_dia / 2
    large_circle_r = large_circle_dia / 2
    half_width = width / 2

    # Centers of the two end circles
    # Place small circle at x=0, large circle at x=length
    x_small = 0.0
    x_large = length

    # Hole diameters
    hole_dia = 0.094737
    hole_r = hole_dia / 2

    # Build the wrench profile as a 2D sketch using a wire/face
    # The profile consists of:
    # - A rectangle body connecting the two circles
    # - Two end circles (larger than or equal to width)
    # We'll use a union of shapes approach in 2D

    # Create the rectangular body
    rect_body = (
        cq.Workplane("XY")
        .center(length / 2, 0)
        .rect(length, width)
        .extrude(thickness)
    )

    # Create small end circle (at x=0)
    small_end = (
        cq.Workplane("XY")
        .center(x_small, 0)
        .circle(small_circle_r)
        .extrude(thickness)
    )

    # Create large end circle (at x=length)
    large_end = (
        cq.Workplane("XY")
        .center(x_large, 0)
        .circle(large_circle_r)
        .extrude(thickness)
    )

    # Union all parts together
    wrench = rect_body.union(small_end).union(large_end)

    # Cut holes in the centers of each end circle
    # Hole in small end
    wrench = (
        wrench
        .faces(">Z").workplane()
        .center(x_small, 0)
        .hole(hole_dia)
    )

    # Hole in large end
    wrench = (
        wrench
        .faces(">Z").workplane()
        .center(x_large, 0)
        .hole(hole_dia)
    )

    return wrench

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997229/gpt_generated.stl")