
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    width = 60      # total width of the rectangle
    height = 40     # total height of the rectangle
    cut = 12        # size of the corner cut on the top two corners
    thickness = 5   # extrusion thickness

    # Define the irregular hexagon vertices
    # Starting from bottom-left, going clockwise:
    # Bottom-left, Bottom-right, Top-right (cut), Top-right corner cut,
    # Top-left corner cut, Top-left (cut)
    #
    # The rectangle spans from (-width/2, -height/2) to (width/2, height/2)
    # Top-right corner is cut diagonally, same for top-left corner

    hw = width / 2
    hh = height / 2

    points = [
        (-hw,      -hh),       # bottom-left
        ( hw,      -hh),       # bottom-right
        ( hw,       hh - cut), # right side, below top-right cut
        ( hw - cut, hh),       # top, right of top-right cut
        (-hw + cut, hh),       # top, left of top-left cut
        (-hw,       hh - cut), # left side, below top-left cut
    ]

    result = (
        cq.Workplane("XY")
        .polyline(points)
        .close()
        .extrude(thickness)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00681547/gpt_generated.stl")