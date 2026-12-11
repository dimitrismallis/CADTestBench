
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Units: meters
    vert_len_y = 0.036   # long vertical rectangle length (in sketch)
    width_x    = 0.0135  # common width
    vert_h_z   = 0.9     # extrusion height for vertical member

    horiz_len_x = 0.24   # horizontal rectangle length (in sketch)
    horiz_thk_z = 0.036  # extrusion height for horizontal member (same as vert_len_y per prompt)

    # Placement: horizontal member attaches 0.15 m below top of vertical member.
    # We'll center the horizontal rectangle on the vertical rectangle in X.
    # We'll place its center in Y so that its far edge is at:
    # y_attach_edge = +vert_len_y/2 - 0.15  (measured down from top edge in Y)
    # Then rectangle center y = y_attach_edge - (horiz_depth_y/2),
    # where horiz_depth_y equals the common width.
    y_top_edge = vert_len_y / 2.0
    y_attach_edge = y_top_edge - 0.15
    horiz_depth_y = width_x
    y_horiz_center = y_attach_edge - horiz_depth_y / 2.0

    # Vertical member: rectangle in XY, extruded in +Z
    vertical = (
        cq.Workplane("XY")
        .rect(width_x, vert_len_y)
        .extrude(vert_h_z)
    )

    # Horizontal member: rectangle in XY, shifted in Y, extruded in +Z
    horizontal = (
        cq.Workplane("XY")
        .center(0, y_horiz_center)
        .rect(horiz_len_x, horiz_depth_y)
        .extrude(horiz_thk_z)
    )

    final_result = vertical.union(horizontal)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00998300/gpt_generated.stl")