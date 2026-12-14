
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Outer trapezoid dimensions
    outer_bottom_width = 80.0
    outer_top_width    = 50.0
    outer_height       = 40.0
    extrude_depth      = 10.0

    # Inner (hole) trapezoid dimensions — slightly smaller
    margin             = 8.0
    inner_bottom_width = outer_bottom_width - 2 * margin
    inner_top_width    = outer_top_width    - 2 * margin
    inner_height       = outer_height       - 2 * margin

    # --- Helper: build trapezoid vertices centered at origin ---
    # The trapezoid is symmetric about the Y-axis.
    # Bottom edge is centered at y = -height/2, top edge at y = +height/2.
    def trap_points(bottom_w, top_w, h):
        half_b = bottom_w / 2.0
        half_t = top_w   / 2.0
        half_h = h       / 2.0
        return [
            (-half_b, -half_h),   # bottom-left
            ( half_b, -half_h),   # bottom-right
            ( half_t,  half_h),   # top-right
            (-half_t,  half_h),   # top-left
        ]

    outer_pts = trap_points(outer_bottom_width, outer_top_width, outer_height)
    inner_pts = trap_points(inner_bottom_width, inner_top_width, inner_height)

    # --- Build outer trapezoid solid ---
    outer_solid = (
        cq.Workplane("XY")
        .moveTo(*outer_pts[0])
        .lineTo(*outer_pts[1])
        .lineTo(*outer_pts[2])
        .lineTo(*outer_pts[3])
        .close()
        .extrude(extrude_depth)
    )

    # --- Build inner trapezoid (the hole cutter) ---
    inner_cutter = (
        cq.Workplane("XY")
        .moveTo(*inner_pts[0])
        .lineTo(*inner_pts[1])
        .lineTo(*inner_pts[2])
        .lineTo(*inner_pts[3])
        .close()
        .extrude(extrude_depth)
    )

    # --- Subtract inner from outer to create the trapezoidal hole ---
    final_result = outer_solid.cut(inner_cutter)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00985482/gpt_generated.stl")