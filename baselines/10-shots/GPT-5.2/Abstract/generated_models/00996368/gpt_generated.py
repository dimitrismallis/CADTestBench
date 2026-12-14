
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    rect_len = 90.0   # rectangle length (X direction)
    rect_wid = 40.0   # rectangle width  (Y direction)
    thickness = 12.0  # extrusion height (Z)

    # Semi-hexagon "length" along the rectangle's long edge (X direction)
    semi_hex_len = (2.0 / 3.0) * rect_len

    # Define a semi-hexagon as the top half of a regular hexagon.
    # For a regular hexagon with circumradius R:
    # - total width (flat-to-flat) in X is 2R
    # - half-hex height in +Y is (sqrt(3)/2)*R
    # We want the base (largest edge) of the semi-hex to match the rectangle's long edge segment length.
    R = semi_hex_len / 2.0
    h = (math.sqrt(3.0) / 2.0) * R

    # Place rectangle with its lower-left corner at origin for easy "starts at one end" placement.
    # Rectangle spans: X=[0, rect_len], Y=[0, rect_wid]
    rect_pts = [
        (0.0, 0.0),
        (rect_len, 0.0),
        (rect_len, rect_wid),
        (0.0, rect_wid),
    ]

    # Semi-hexagon attached to the rectangle's top long edge (Y=rect_wid),
    # starting at the rectangle's left end (x=0) and extending to x=semi_hex_len.
    # Base (largest edge) is the segment from (0, rect_wid) to (semi_hex_len, rect_wid).
    semi_hex_pts = [
        (0.0, rect_wid),                 # left end of base
        (semi_hex_len, rect_wid),         # right end of base
        (semi_hex_len, rect_wid + h),     # upper-right corner
        (R, rect_wid + 2.0 * h),          # top vertex
        (0.0, rect_wid + h),              # upper-left corner
    ]

    # Build a single closed profile by walking around the outer boundary:
    # rectangle bottom -> right side -> top to start of semi-hex -> around semi-hex -> back to left side -> close
    profile_pts = [
        (0.0, 0.0),
        (rect_len, 0.0),
        (rect_len, rect_wid),
        (semi_hex_len, rect_wid),         # move along top edge to where semi-hex ends
        (semi_hex_len, rect_wid + h),
        (R, rect_wid + 2.0 * h),
        (0.0, rect_wid + h),
        (0.0, rect_wid),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(profile_pts)
        .close()
        .extrude(thickness)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00996368/gpt_generated.stl")