
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    width = 60.0       # full width of the rectangle base
    height = 40.0      # full height of the rectangle base
    cut = 12.0         # size of the corner cuts on the top two corners
    thickness = 4.0    # extrusion thickness

    # --- Build the irregular hexagon profile ---
    # Start from bottom-left corner and go clockwise:
    # Bottom-left  -> Bottom-right -> Top-right (cut) -> Top-center-right ->
    # Top-center-left -> Top-left (cut) -> back to Bottom-left
    #
    # The top-right corner is cut diagonally:
    #   instead of going to (width/2, height/2),
    #   we go to (width/2 - cut, height/2) then (width/2, height/2 - cut)
    #
    # Similarly for the top-left corner:
    #   instead of going to (-width/2, height/2),
    #   we go to (-width/2 + cut, height/2) then (-width/2, height/2 - cut)

    half_w = width / 2.0
    half_h = height / 2.0

    # Define vertices of the irregular hexagon (clockwise from bottom-left)
    pts = [
        (-half_w, -half_h),           # bottom-left
        ( half_w, -half_h),           # bottom-right
        ( half_w,  half_h - cut),     # right side, below top-right cut
        ( half_w - cut,  half_h),     # top edge, right of top-right cut
        (-half_w + cut,  half_h),     # top edge, left of top-left cut
        (-half_w,  half_h - cut),     # left side, below top-left cut
    ]

    # Build the profile using the Sketch API
    sketch = (
        cq.Sketch()
        .polygon(pts)
    )

    # Extrude the sketch
    result = (
        cq.Workplane("XY")
        .placeSketch(sketch)
        .extrude(thickness)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00681547/gpt_generated.stl")