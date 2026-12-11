
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # First cylinder: diameter 1.5, height 0.06
    first_cylinder = (
        cq.Workplane("XY")
        .circle(1.5 / 2)
        .extrude(0.06)
    )

    # Second cylinder: diameter 0.75, height 0.375, centered on first
    second_cylinder = (
        cq.Workplane("XY")
        .circle(0.75 / 2)
        .extrude(0.375)
    )

    # Union the two cylinders
    result = first_cylinder.union(second_cylinder)

    # Rectangle cut parameters:
    # length = 0.21 (along X), width = 0.45 (along Y)
    # Positioned on the right side of the second cylinder
    # Padding of 0.12 from the edge of the first cylinder (radius = 0.75)
    # Right edge of rectangle is at: 0.75 - 0.12 = 0.63 from center
    # Left edge of rectangle is at: 0.63 - 0.21 = 0.42 from center
    # Center X of rectangle: 0.63 - 0.21/2 = 0.63 - 0.105 = 0.525
    rect_length = 0.21
    rect_width = 0.45
    first_radius = 1.5 / 2  # 0.75
    padding = 0.12

    right_edge_x = first_radius - padding  # 0.75 - 0.12 = 0.63
    rect_center_x = right_edge_x - rect_length / 2  # 0.63 - 0.105 = 0.525
    rect_center_y = 0.0

    # Create the cutting box (tall enough to cut through everything)
    cut_box = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(rect_center_x, rect_center_y, 0))
        .box(rect_length, rect_width, 0.375 + 0.06, centered=True)
        .translate((0, 0, (0.375 + 0.06) / 2))
    )

    # Actually, let's build the cut box properly
    cut_box = (
        cq.Workplane("XY")
        .center(rect_center_x, rect_center_y)
        .box(rect_length, rect_width, 0.375 + 0.06, centered=True)
    )
    # Move it up so it starts at z=0
    cut_box = cut_box.translate((0, 0, (0.375 + 0.06) / 2))

    result = result.cut(cut_box)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00520671/gpt_generated.stl")