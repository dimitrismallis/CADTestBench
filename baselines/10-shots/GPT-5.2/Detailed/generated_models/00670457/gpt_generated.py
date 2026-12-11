
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    rect_len = 0.051687   # shorter edge of the rectangle (also trapezium base)
    rect_wid = 0.120604   # longer edge of the rectangle

    height = 0.75

    # Trapezium (isosceles) parameters (not specified in prompt, choose reasonable values)
    trap_height = rect_wid * 0.6          # extends outward from the rectangle
    top_len = rect_len * 0.6              # shorter top edge to make an isosceles trapezium

    # Build a 2D profile in XY:
    # - Rectangle spans x:[-rect_len/2, +rect_len/2], y:[0, rect_wid]
    # - Trapezium attaches to rectangle's shorter edge at y=0 with base length = rect_len,
    #   and extends into negative y by trap_height.
    base_half = rect_len / 2.0
    top_half = top_len / 2.0

    pts = [
        (-base_half, 0.0),                 # start at lower-left of rectangle short edge
        (-base_half, rect_wid),            # up left edge
        ( base_half, rect_wid),            # across top
        ( base_half, 0.0),                 # down right edge to the shared edge with trapezium
        ( top_half, -trap_height),         # trapezium right top (away from rectangle)
        (-top_half, -trap_height),         # trapezium left top
    ]

    profile = cq.Workplane("XY").polyline(pts).close()

    final_result = profile.extrude(height)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00670457/gpt_generated.stl")