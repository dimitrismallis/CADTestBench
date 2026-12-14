
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Outer trapezoid dimensions
    # Bottom base: 80mm, Top base: 50mm, Height: 40mm, Thickness (extrusion): 10mm
    outer_bottom = 80
    outer_top = 50
    outer_height = 40

    # Inner (hole) trapezoid dimensions - smaller than outer
    inner_bottom = 60
    inner_top = 35
    inner_height = 28

    # Define outer trapezoid vertices (centered at origin)
    outer_pts = [
        (-outer_bottom / 2, 0),
        ( outer_bottom / 2, 0),
        ( outer_top / 2,    outer_height),
        (-outer_top / 2,    outer_height),
    ]

    # Define inner trapezoid vertices (centered, offset upward slightly to center the hole)
    # Center the hole vertically within the outer trapezoid
    y_offset = (outer_height - inner_height) / 2
    inner_pts = [
        (-inner_bottom / 2, y_offset),
        ( inner_bottom / 2, y_offset),
        ( inner_top / 2,    y_offset + inner_height),
        (-inner_top / 2,    y_offset + inner_height),
    ]

    extrude_depth = 10

    # Create outer trapezoid solid
    outer = (
        cq.Workplane("XY")
        .polyline(outer_pts)
        .close()
        .extrude(extrude_depth)
    )

    # Create inner trapezoid solid (to be subtracted)
    inner = (
        cq.Workplane("XY")
        .polyline(inner_pts)
        .close()
        .extrude(extrude_depth)
    )

    # Subtract inner from outer to create the trapezoidal hole
    result = outer.cut(inner)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00985482/gpt_generated.stl")