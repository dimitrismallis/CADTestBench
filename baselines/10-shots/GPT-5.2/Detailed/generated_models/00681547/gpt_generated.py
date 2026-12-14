
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base rectangle (XY sketch)
    length = 0.043025   # X dimension
    width  = 0.985934   # Y dimension

    # Corner-cut definitions from prompt
    extrude_h = 1.39258

    # "remaining top edge lengths are equal to the height of the box minus 1.19693 units"
    # Interpret as the inset depth (along X) of the top corner cuts:
    top_edge_len = extrude_h - 1.19693  # length of remaining top horizontal edges
    cut_depth_x = (length - top_edge_len) / 2.0  # inset from left/right along X

    # "width of each cut from the side edges should be half of the difference between the box width and 0.563939 units"
    cut_from_sides_y = (width - 0.563939) / 2.0  # amount trimmed down from each top corner along Y

    # Clamp to avoid invalid geometry if parameters are inconsistent
    cut_depth_x = max(0.0, min(cut_depth_x, length / 2.0))
    cut_from_sides_y = max(0.0, min(cut_from_sides_y, width))

    # Build irregular hexagon by taking rectangle and slicing off two top corners
    wp = cq.Workplane("XY")

    # Start with the rectangle centered at origin
    base = wp.rect(length, width)

    # Construct hexagon points (counter-clockwise), with top edge in +Y direction
    xL = -length / 2.0
    xR =  length / 2.0
    yB = -width / 2.0
    yT =  width / 2.0

    # Points after cutting top-left and top-right corners
    pts = [
        (xL, yB),                                  # bottom-left
        (xR, yB),                                  # bottom-right
        (xR, yT - cut_from_sides_y),                # up right side to start of chamfer
        (xR - cut_depth_x, yT),                     # chamfer to top edge
        (xL + cut_depth_x, yT),                     # along top edge
        (xL, yT - cut_from_sides_y),                # chamfer down to left side
    ]

    result = (
        wp
        .polyline(pts)
        .close()
        .extrude(extrude_h)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00681547/gpt_generated.stl")