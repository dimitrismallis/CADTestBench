
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given; CadQuery assumes mm, but we keep raw units) ---
    length = 0.75
    width = 0.340821
    height = 0.031444

    left_margin = 0.117823
    right_margin = 0.16366

    offset = 0.047166  # inset for the inner trapezoid (hole)

    # --- Helper: build an isosceles-ish trapezoid defined by top/bottom widths and height ---
    # We interpret:
    # - "length" as the bottom base (along X)
    # - "width"  as the trapezoid height (along Y)
    # - left/right margins define how much the top base is inset from the bottom base on each side
    bottom_w = length
    top_w = length - left_margin - right_margin
    trap_h = width

    if top_w <= 0:
        raise ValueError("Top width computed from margins is non-positive. Check margins vs length.")

    # Outer trapezoid vertices (counter-clockwise), centered in Y about 0, bottom at y=-h/2, top at y=+h/2
    yb = -trap_h / 2.0
    yt =  trap_h / 2.0
    outer_pts = [
        (-bottom_w / 2.0, yb),                 # bottom-left
        ( bottom_w / 2.0, yb),                 # bottom-right
        ( bottom_w / 2.0 - right_margin, yt),  # top-right
        (-bottom_w / 2.0 + left_margin, yt),   # top-left
    ]

    # Inner trapezoid (hole) is an offset/inset of the outer trapezoid by 'offset'
    # We approximate this by shrinking both bases by 2*offset and reducing height by 2*offset,
    # while keeping the same left/right margin proportions.
    inner_trap_h = trap_h - 2.0 * offset
    if inner_trap_h <= 0:
        raise ValueError("Offset too large: inner trapezoid height becomes non-positive.")

    inner_bottom_w = bottom_w - 2.0 * offset
    if inner_bottom_w <= 0:
        raise ValueError("Offset too large: inner bottom width becomes non-positive.")

    # Keep the same top inset amounts, but also inset them by offset to maintain clearance to edges.
    inner_left_margin = left_margin + offset
    inner_right_margin = right_margin + offset
    inner_top_w = inner_bottom_w - inner_left_margin - inner_right_margin
    if inner_top_w <= 0:
        raise ValueError("Offset too large: inner top width becomes non-positive.")

    iyb = -inner_trap_h / 2.0
    iyt =  inner_trap_h / 2.0
    inner_pts = [
        (-inner_bottom_w / 2.0, iyb),
        ( inner_bottom_w / 2.0, iyb),
        ( inner_bottom_w / 2.0 - inner_right_margin, iyt),
        (-inner_bottom_w / 2.0 + inner_left_margin, iyt),
    ]

    # --- Build solid and cut trapezoidal recess through ---
    solid = (
        cq.Workplane("XY")
        .polyline(outer_pts).close()
        .extrude(height)
    )

    final_result = (
        solid
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .polyline(inner_pts).close()
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00985482/gpt_generated.stl")