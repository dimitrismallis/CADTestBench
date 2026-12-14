
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    rect_h = 0.2727275
    rect_len = 0.477273
    tri_base = 0.204545
    prism_width = 0.75  # extrusion distance (+Z)

    # Construct a "house" pentagon:
    # - Bottom is a rectangle of length rect_len and height rect_h
    # - Top is an isosceles triangle centered on the rectangle, with base tri_base
    #
    # Since no triangle height is specified, choose it so the roof sides go from
    # the triangle base endpoints to the top corners of the rectangle.
    # That makes the apex vertically above the rectangle center.
    #
    # Rectangle top corners: (±rect_len/2, rect_h)
    # Triangle base endpoints: (±tri_base/2, rect_h)
    # Let apex be at (0, rect_h + tri_h).
    # Require distance from apex to each rectangle top corner equals distance to corresponding base endpoint linewise,
    # giving tri_h = (rect_len - tri_base)/2 for 45° roof lines in this construction.
    tri_h = max(0.0, (rect_len - tri_base) / 2.0)

    xL = -rect_len / 2.0
    xR = rect_len / 2.0
    y0 = 0.0
    y1 = rect_h

    xbL = -tri_base / 2.0
    xbR = tri_base / 2.0
    apex = (0.0, y1 + tri_h)

    pts = [
        (xL, y0),      # bottom-left
        (xR, y0),      # bottom-right
        (xR, y1),      # top-right of rectangle
        apex,          # apex
        (xL, y1),      # top-left of rectangle
    ]

    # Build and extrude the closed pentagon profile
    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(prism_width)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00670105/gpt_generated.stl")