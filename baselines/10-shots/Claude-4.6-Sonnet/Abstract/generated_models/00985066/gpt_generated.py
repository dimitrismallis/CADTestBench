
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    table_width = 80      # total width of the table
    table_depth = 50      # depth (extrusion length)
    
    leg_width = 12        # width of each leg (slightly larger than top thickness)
    top_thickness = 9     # thickness of the horizontal top section
    total_height = 50     # total height of the upside-down table
    
    leg_height = total_height - top_thickness  # height of the legs

    # Build a "U"-shaped profile (upside-down table cross-section)
    # The shape looks like: two vertical columns connected by a horizontal bar at the top
    # When extruded, it resembles an inverted table.
    #
    # Profile points (drawn in XZ plane, extruded in Y):
    # Starting from bottom-left of left leg, going clockwise:
    #
    #   (0, total_height) -------- (table_width, total_height)   <- top of horizontal bar
    #   (0, leg_height)   |        | (table_width, leg_height)
    #   (leg_width, leg_height) -- (table_width - leg_width, leg_height)  <- inner top
    #   (leg_width, 0)             (table_width - leg_width, 0)  <- bottom of legs
    #
    # Closed polygon for the U-shape:

    pts = [
        (0, 0),                                      # bottom-left of left leg
        (leg_width, 0),                              # bottom-right of left leg
        (leg_width, leg_height),                     # inner top of left leg
        (table_width - leg_width, leg_height),       # inner top of right leg
        (table_width - leg_width, 0),                # bottom-left of right leg
        (table_width, 0),                            # bottom-right of right leg
        (table_width, total_height),                 # top-right corner
        (0, total_height),                           # top-left corner
    ]

    result = (
        cq.Workplane("XZ")
        .polyline(pts)
        .close()
        .extrude(table_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00985066/gpt_generated.stl")