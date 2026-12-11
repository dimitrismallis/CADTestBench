
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_radius = 20.0
    outer_height = 4.0

    inner_radius = 8.0
    inner_height = 12.0

    rect_width = 6.0
    rect_depth = 4.0
    rect_height = inner_height + outer_height  # tall enough to cut through both

    # --- Outer cylinder (base, slightly extruded) ---
    outer_cyl = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(outer_height)
    )

    # --- Inner cylinder (centered on top of outer, taller extrusion) ---
    inner_cyl = (
        cq.Workplane("XY")
        .circle(inner_radius)
        .extrude(outer_height + inner_height)
    )

    # --- Combine outer and inner cylinders ---
    combined = outer_cyl.union(inner_cyl)

    # --- Rectangle cut on the right side of the inner cylinder ---
    # Position the rectangle so its left edge touches the right side of the inner cylinder
    # Center X of rect = inner_radius + rect_depth / 2
    rect_center_x = inner_radius + rect_depth / 2.0
    rect_center_z = (outer_height + inner_height) / 2.0

    cut_box = (
        cq.Workplane("XY")
        .center(rect_center_x, 0)
        .rect(rect_depth, rect_width)
        .extrude(rect_height)
    )

    # --- Cut the rectangle from the combined shape ---
    final_result = combined.cut(cut_box)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00520671/gpt_generated.stl")