
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # First (outer) cylinder - large base, slightly extruded
    outer_radius = 30
    outer_height = 5

    outer_cylinder = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(outer_height)
    )

    # Second (inner) cylinder - smaller, centered on the first, extruded taller
    inner_radius = 10
    inner_height = 25

    inner_cylinder = (
        cq.Workplane("XY")
        .circle(inner_radius)
        .extrude(inner_height)
    )

    # Combine outer and inner cylinders
    combined = outer_cylinder.union(inner_cylinder)

    # Cut a small rectangle on the right side of the inner cylinder
    # Position it so it cuts into the outer cylinder on the right of the inner cylinder
    rect_width = 10    # width in X direction
    rect_depth = 8     # depth in Y direction
    rect_height = outer_height + inner_height  # full height to cut through

    # Place the rectangle to the right of the inner cylinder
    # Right edge of inner cylinder is at x = inner_radius = 10
    # So we position the rectangle starting just at the inner cylinder's right edge
    rect_x_offset = inner_radius + rect_width / 2  # center of rectangle in X

    cut_box = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(rect_x_offset, 0, 0))
        .box(rect_width, rect_depth, rect_height, centered=True)
        # Shift box up so it starts at Z=0
        .translate((0, 0, rect_height / 2))
    )

    # Perform the cut
    result = combined.cut(cut_box)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00520671/gpt_generated.stl")