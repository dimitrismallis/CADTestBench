
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    base_w = 80.0          # triangle base width
    height = 70.0          # triangle height
    bottom_round_r = 8.0   # rounding radius for the two bottom corners (in 2D sketch)
    top_cut_y = 55.0       # y-level where the top corner is cut off (creates a flat top edge)
    thickness = 8.0        # extrusion thickness

    hole_d = 3.0           # small hole diameter
    hole_offset = 7.0      # offset distance from each corner along the angle bisector-ish direction

    # --- 2D profile: isosceles triangle with rounded bottom corners and a flat top ---
    # Coordinate system: sketch on XY plane, with triangle in XY and extrude +Z
    # Triangle vertices (before modifications):
    #   left  = (-base_w/2, 0)
    #   right = ( base_w/2, 0)
    #   top   = (0, height)
    left = (-base_w / 2.0, 0.0)
    right = (base_w / 2.0, 0.0)
    top = (0.0, height)

    # Intersections of the triangle sides with the horizontal cut line y = top_cut_y
    # Left side line from left->top: x(y) = -base_w/2 + (base_w/2)*(y/height)
    # Right side line from right->top: x(y) = base_w/2 - (base_w/2)*(y/height)
    x_at_cut = (base_w / 2.0) * (1.0 - top_cut_y / height)
    cut_left = (-x_at_cut, top_cut_y)
    cut_right = (x_at_cut, top_cut_y)

    # Build the closed wire (polygon) then fillet the two bottom vertices in 2D
    profile = (
        cq.Workplane("XY")
        .polyline([left, right, cut_right, cut_left])
        .close()
        # Fillet only the two bottom vertices (left and right)
        .vertices()
        .filter(lambda v: abs(v.X - left[0]) < 1e-6 and abs(v.Y - left[1]) < 1e-6
                         or abs(v.X - right[0]) < 1e-6 and abs(v.Y - right[1]) < 1e-6)
        .fillet(bottom_round_r)
    )

    # --- Holes near each "corner" (left-bottom, right-bottom, and near the top flat edge center) ---
    # Place holes slightly inward from corners.
    # Bottom-left: move inward (+x, +y)
    # Bottom-right: move inward (-x, +y)
    # Top: place near the middle of the flat top edge, slightly downward
    hole_pts = [
        (left[0] + hole_offset, left[1] + hole_offset),
        (right[0] - hole_offset, right[1] + hole_offset),
        (0.0, top_cut_y - hole_offset),
    ]

    # Extrude and cut holes through
    result = (
        profile
        .extrude(thickness)
        .faces(">Z").workplane()
        .pushPoints(hole_pts)
        .hole(hole_d)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00998356/gpt_generated.stl")