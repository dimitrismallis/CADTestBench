
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    length = 0.75
    width = 0.340821
    height = 0.031444

    right_margin = 0.16366
    left_margin  = 0.117823

    # Hole offset from all edges of the trapezoid
    offset = 0.047166

    # Define outer trapezoid in XY:
    # We interpret "length" as the Y-extent, and "width" as the bottom X-extent.
    # The top edge is shortened by (left_margin + right_margin) relative to the bottom edge.
    bottom_y = -length / 2.0
    top_y    =  length / 2.0

    # Bottom edge endpoints
    bL = (-width / 2.0, bottom_y)
    bR = ( width / 2.0, bottom_y)

    # Top edge endpoints (inset from left/right by given margins)
    tL = (-width / 2.0 + left_margin,  top_y)
    tR = ( width / 2.0 - right_margin, top_y)

    outer_pts = [bL, bR, tR, tL]

    # Create solid trapezoid
    solid = (
        cq.Workplane("XY")
        .polyline(outer_pts)
        .close()
        .extrude(height)
    )

    # Create inner trapezoid (hole) by offsetting the outer wire inward.
    # Use the top face workplane so the cut goes down through the part.
    result = (
        solid
        .faces(">Z").workplane()
        .polyline(outer_pts).close()
        .wire()
        .offset2D(-offset)          # inward offset to make smaller trapezoid
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00985482/gpt_generated.stl")