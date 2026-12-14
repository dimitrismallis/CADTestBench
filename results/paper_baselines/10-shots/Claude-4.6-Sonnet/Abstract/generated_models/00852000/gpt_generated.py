
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    sq_size = 40.0        # Square side length
    sq_height = 8.0       # Square extrusion height
    wall_thickness = 3.0  # Wall thickness for hollow shell
    shell_thickness = 2.0 # Top/bottom thickness

    center_cyl_r = 5.0    # Central cylinder radius
    center_cyl_h = 6.0    # Central cylinder height (less than sq_height)

    corner_cyl_r = 3.5    # Corner cylinder radius (slightly smaller than center)
    corner_cyl_h = 5.0    # Corner cylinder height (slightly less than sq_height)
    corner_offset = 13.0  # Distance from center to each corner cylinder center

    # 1. Create the hollow box (shell) — box with top face kept, hollowed inside
    box = (
        cq.Workplane("XY")
        .box(sq_size, sq_size, sq_height, centered=(True, True, False))
    )

    # Hollow out the inside: subtract an inner box that goes from bottom up,
    # leaving walls on sides and a top cap, but open at the bottom
    inner_w = sq_size - 2 * wall_thickness
    inner_h = sq_height - shell_thickness  # keep top face solid

    inner_box = (
        cq.Workplane("XY")
        .box(inner_w, inner_w, inner_h, centered=(True, True, False))
    )

    hollow_box = box.cut(inner_box)

    # 2. Central cylinder at the bottom center, extruded upward
    center_cyl = (
        cq.Workplane("XY")
        .circle(center_cyl_r)
        .extrude(center_cyl_h)
    )

    # 3. Four corner cylinders on top of the square, near each corner
    # They sit on top of the square (z = sq_height) and extrude upward
    corner_positions = [
        ( corner_offset,  corner_offset),
        (-corner_offset,  corner_offset),
        ( corner_offset, -corner_offset),
        (-corner_offset, -corner_offset),
    ]

    corner_cyls = None
    for (cx, cy) in corner_positions:
        cyl = (
            cq.Workplane("XY")
            .workplane(offset=sq_height)
            .center(cx, cy)
            .circle(corner_cyl_r)
            .extrude(corner_cyl_h)
        )
        if corner_cyls is None:
            corner_cyls = cyl
        else:
            corner_cyls = corner_cyls.union(cyl)

    # Combine everything
    result = hollow_box.union(center_cyl).union(corner_cyls)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00852000/gpt_generated.stl")