
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Overall table dimensions
    table_width   = 80.0   # total width of the table
    table_depth   = 50.0   # depth (extrusion length)
    
    # Horizontal top slab (when upside-down, this is the flat base on top)
    slab_height   = 10.0   # thickness of the horizontal slab
    
    # Legs (columns) — slightly wider than the slab thickness
    leg_width     = 14.0   # width of each leg (slightly larger than slab_height)
    leg_height    = 30.0   # how far the legs extend downward
    
    # Total height of the object
    total_height  = slab_height + leg_height

    # The "U" shape (upside-down U = inverted table) is drawn in the XY plane:
    #
    #   Left leg    Slab (top)    Right leg
    #   |‾‾‾‾‾|‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾|‾‾‾‾‾|
    #   |     |                 |     |
    #   |_____|                 |_____|
    #
    # We draw the outline as a closed wire starting from bottom-left corner,
    # going clockwise.

    half_w = table_width / 2.0

    # X coordinates
    x0 = -half_w                    # far left
    x1 = -half_w + leg_width        # inner left
    x2 =  half_w - leg_width        # inner right
    x3 =  half_w                    # far right

    # Y coordinates (Y = 0 is the bottom of the legs, Y = total_height is the top of slab)
    y0 = 0.0                        # bottom of legs
    y1 = leg_height                 # top of legs / bottom of slab
    y2 = total_height               # top of slab

    # Draw the closed "U" profile (upside-down U shape)
    profile = (
        cq.Workplane("XY")
        .moveTo(x0, y0)             # bottom-left of left leg
        .lineTo(x1, y0)             # bottom-right of left leg
        .lineTo(x1, y1)             # inner top of left leg
        .lineTo(x2, y1)             # inner top of right leg
        .lineTo(x2, y0)             # bottom-left of right leg
        .lineTo(x3, y0)             # bottom-right of right leg
        .lineTo(x3, y2)             # top-right corner of slab
        .lineTo(x0, y2)             # top-left corner of slab
        .close()                    # back to bottom-left of left leg
    )

    # Extrude the profile along the Z axis (depth of the table)
    final_result = profile.extrude(table_depth)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00985066/gpt_generated.stl")