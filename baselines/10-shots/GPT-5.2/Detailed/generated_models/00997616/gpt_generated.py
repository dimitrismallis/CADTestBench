
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base dimensions
    w = 1.30586
    h_rect = 0.616516
    h_total = 1.25576
    h_tri = h_total - h_rect  # height of top isosceles triangle

    # Corner cutout triangle dimensions (bottom-left and bottom-right)
    cut_base = 0.019678   # along bottom edge (X direction)
    cut_height = 0.101205 # along side edge (Y direction)

    thickness = 0.023051

    # Build 2D profile in XY:
    # Start with a rectangle whose bottom edge is on y=0 and top on y=h_rect,
    # centered in X about x=0.
    xL = -w / 2.0
    xR =  w / 2.0

    # Top apex of the isosceles triangle
    apex = (0.0, h_total)

    # Define polygon points CCW, incorporating corner cutouts at bottom corners.
    # Bottom-left cut removes the corner by replacing (xL,0) with (xL+cut_base,0) and (xL,cut_height).
    # Bottom-right cut similarly replaces (xR,0) with (xR-cut_base,0) and (xR,cut_height).
    pts = [
        (xL + cut_base, 0.0),     # bottom edge after left cut
        (xR - cut_base, 0.0),     # bottom edge before right cut
        (xR, cut_height),         # up right edge after cut
        (xR, h_rect),             # top-right of rectangle
        apex,                      # triangle apex
        (xL, h_rect),             # top-left of rectangle
        (xL, cut_height),         # down left edge after cut
    ]

    plate = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(thickness)
    )

    # Rotate -90 deg about Z, then translate center to (0.605354, -0.75, 0)
    plate = plate.rotate((0, 0, 0), (0, 0, 1), -90)

    # Move the solid so its bounding-box center is at the requested location.
    target = cq.Vector(0.605354, -0.75, 0.0)
    bb = plate.val().BoundingBox()
    current_center = cq.Vector(
        (bb.xmin + bb.xmax) / 2.0,
        (bb.ymin + bb.ymax) / 2.0,
        (bb.zmin + bb.zmax) / 2.0,
    )
    plate = plate.translate(target - current_center)

    final_result = plate
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997616/gpt_generated.stl")