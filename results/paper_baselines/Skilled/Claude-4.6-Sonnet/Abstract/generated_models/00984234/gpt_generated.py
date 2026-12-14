
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_width   = 80.0
    rect_height  = 50.0
    extrude_dist =  5.0

    corner_w     = 10.0   # width of corner cutouts
    corner_h     = 10.0   # height of corner cutouts

    # --- Build the profile using a closed wire ---
    # We trace the outline counter-clockwise starting from bottom-left corner
    # (after the cutout notch), going around the perimeter.
    #
    # Coordinate system (XY plane):
    #   Bottom-left  of full rect : (0, 0)
    #   Bottom-right of full rect : (rect_width, 0)
    #   Top-right    of full rect : (rect_width, rect_height)
    #   Top-left     of full rect : (0, rect_height)
    #
    # The two corner cutouts remove a (corner_w x corner_h) notch from
    # the bottom-left and bottom-right corners.

    profile = (
        cq.Workplane("XY")
        .moveTo(0, corner_h)                          # start above BL notch
        .lineTo(0, rect_height)                       # left edge up
        .lineTo(rect_width, rect_height)              # top edge right
        .lineTo(rect_width, corner_h)                 # right edge down to BR notch top
        .lineTo(rect_width - corner_w, corner_h)      # BR notch — inward
        .lineTo(rect_width - corner_w, 0)             # BR notch — down
        .lineTo(corner_w, 0)                          # bottom edge (between notches)
        .lineTo(corner_w, corner_h)                   # BL notch — up
        .lineTo(0, corner_h)                          # BL notch — back to start
        .close()
    )

    # --- Extrude the profile ---
    final_result = profile.extrude(extrude_dist)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00984234/gpt_generated.stl")