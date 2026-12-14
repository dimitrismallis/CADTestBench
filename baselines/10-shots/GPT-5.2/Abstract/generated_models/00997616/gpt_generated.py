
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    rect_w = 80.0          # longer edge length (X direction)
    rect_h = 40.0          # rectangle height (Y direction)
    tri_h  = 30.0          # height of the isosceles triangle added on top
    cut_w  = 12.0          # width of each bottom corner cutout triangle
    cut_h  = 10.0          # height of each bottom corner cutout triangle
    thickness = 3.0        # extrusion thickness (Z)

    # Base rectangle (centered on origin)
    base = cq.Workplane("XY").rect(rect_w, rect_h)

    # Isosceles triangle attached to the top edge of the rectangle.
    # Its base equals the rectangle's longer edge (rect_w) and lies on y = +rect_h/2.
    y_top = rect_h / 2.0
    tri = (
        cq.Workplane("XY")
        .polyline([
            (-rect_w/2.0, y_top),   # left base corner
            ( rect_w/2.0, y_top),   # right base corner
            ( 0.0,        y_top + tri_h),  # apex
        ])
        .close()
    )

    # Combine rectangle + triangle into a pentagon-like outline
    outline = base.union(tri)

    # Bottom corner cutouts: small right triangles removed from bottom-left and bottom-right
    y_bot = -rect_h / 2.0

    cut_left = (
        cq.Workplane("XY")
        .polyline([
            (-rect_w/2.0, y_bot),                 # bottom-left corner
            (-rect_w/2.0 + cut_w, y_bot),         # move right
            (-rect_w/2.0, y_bot + cut_h),         # move up
        ])
        .close()
    )

    cut_right = (
        cq.Workplane("XY")
        .polyline([
            ( rect_w/2.0, y_bot),                 # bottom-right corner
            ( rect_w/2.0 - cut_w, y_bot),         # move left
            ( rect_w/2.0, y_bot + cut_h),         # move up
        ])
        .close()
    )

    sketch = outline.cut(cut_left).cut(cut_right)

    # Extrude the final sketch into a plate
    final_result = sketch.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997616/gpt_generated.stl")