
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    w = 60.0          # overall width of the starting rectangle
    h = 40.0          # overall height of the starting rectangle
    cut_left = 12.0   # how much to cut in from the top-left corner (along X)
    cut_right = 20.0  # how much to cut in from the top-right corner (along X)
    thickness = 3.0   # tile thickness (small extrusion)

    # Define an irregular hexagon by "cutting off" the top two corners of a rectangle.
    # Rectangle corners would be: (-w/2,-h/2), (w/2,-h/2), (w/2,h/2), (-w/2,h/2)
    # After cutting top corners, the top edge becomes two slanted edges meeting a shorter top segment.
    pts = [
        (-w/2, -h/2),                 # bottom-left
        ( w/2, -h/2),                 # bottom-right
        ( w/2,  h/2 - 0.0),           # top-right original corner (will be replaced by cut)
        ( w/2 - cut_right,  h/2),     # new point on top edge after cutting top-right
        (-w/2 + cut_left,   h/2),     # new point on top edge after cutting top-left
        (-w/2,  h/2 - 0.0),           # top-left original corner (will be replaced by cut)
    ]

    # Build the sketch as a closed polyline, then extrude
    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(thickness)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00681547/gpt_generated.stl")