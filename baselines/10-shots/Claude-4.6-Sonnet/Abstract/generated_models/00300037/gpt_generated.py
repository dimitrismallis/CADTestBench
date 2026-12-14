
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # U-shape dimensions
    outer_width = 60
    outer_height = 50
    thickness = 10
    extrude_height = 20

    # U-shaped sketch: outer rectangle minus inner rectangle (open at top)
    # The U-shape consists of:
    # - Left arm
    # - Right arm
    # - Bottom bar
    # We'll build it as a closed polygon

    # Outer boundary of U (full rectangle)
    # Inner cutout: top-center opening
    inner_width = outer_width - 2 * thickness
    inner_height = outer_height - thickness  # open at top

    # U-shape polygon points (counterclockwise)
    # Bottom-left corner at (-outer_width/2, -outer_height/2)
    ow = outer_width / 2
    oh = outer_height / 2

    # Outer rectangle corners (going around)
    # Inner cutout (the opening at the top)
    # We define the U as a polygon with a hole or as a single closed wire

    # Points for U-shape (single closed polygon):
    # Start at bottom-left, go clockwise around outer, then inner cutout
    pts = [
        (-ow, -oh),           # bottom-left outer
        ( ow, -oh),           # bottom-right outer
        ( ow,  oh),           # top-right outer
        ( ow - thickness, oh),# top-right inner
        ( ow - thickness, -oh + thickness),  # inner bottom-right
        (-ow + thickness, -oh + thickness),  # inner bottom-left
        (-ow + thickness, oh),# top-left inner
        (-ow, oh),            # top-left outer
    ]

    u_shape = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_height)
    )

    # Square dimensions
    sq_size = thickness * 1.5  # 15mm squares, slightly larger than thickness to overlap

    # Bottom-left square: centered so it overlaps with the bottom-left corner of U
    # Bottom-left corner of U is at (-ow, -oh)
    # We want the square to overlap slightly, so center it near that corner
    overlap = thickness * 0.5  # 5mm overlap

    # Left square: positioned so its right edge overlaps into the U's left arm
    # and its top edge overlaps into the U's bottom bar
    left_sq_cx = -ow - sq_size / 2 + overlap
    left_sq_cy = -oh - sq_size / 2 + overlap

    left_square = (
        cq.Workplane("XY")
        .center(left_sq_cx, left_sq_cy)
        .rect(sq_size, sq_size)
        .extrude(extrude_height)
    )

    # Right square: mirrored on the right side
    right_sq_cx = ow + sq_size / 2 - overlap
    right_sq_cy = -oh - sq_size / 2 + overlap

    right_square = (
        cq.Workplane("XY")
        .center(right_sq_cx, right_sq_cy)
        .rect(sq_size, sq_size)
        .extrude(extrude_height)
    )

    # Combine all three parts
    result = u_shape.union(left_square).union(right_square)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00300037/gpt_generated.stl")