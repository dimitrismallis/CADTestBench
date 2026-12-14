
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    rect_len = 80.0   # larger side of rectangle (X direction)
    rect_wid = 40.0   # smaller side of rectangle (Y direction)

    trap_long = rect_len   # longer parallel side of trapezium equals larger side of rectangle
    trap_short = 50.0      # smaller parallel side (attached to rectangle)
    trap_height = 25.0     # distance between the parallel sides (in Y)

    extrude_amt = 120.0    # "large amount"

    # --- Build a single closed 2D profile: rectangle + attached isosceles trapezium ---
    # Place rectangle centered at origin. Attach trapezium to the +Y long edge of rectangle.
    y_top = rect_wid / 2.0
    y_bot = -rect_wid / 2.0
    x_left = -rect_len / 2.0
    x_right = rect_len / 2.0

    # Trapezium: short base coincident with rectangle's top edge (y = y_top)
    # Long base is above it at y = y_top + trap_height, centered on X axis (isosceles).
    x_short_left = -trap_short / 2.0
    x_short_right = trap_short / 2.0
    x_long_left = -trap_long / 2.0
    x_long_right = trap_long / 2.0
    y_trap_top = y_top + trap_height

    profile = (
        cq.Workplane("XY")
        # Start at rectangle bottom-left, go around rectangle to top-left
        .moveTo(x_left, y_bot)
        .lineTo(x_right, y_bot)
        .lineTo(x_right, y_top)
        # Move along rectangle top edge to the right end of the trapezium short base
        .lineTo(x_short_right, y_top)
        # Up right slanted side to long base
        .lineTo(x_long_right, y_trap_top)
        # Across long base
        .lineTo(x_long_left, y_trap_top)
        # Down left slanted side to left end of short base
        .lineTo(x_short_left, y_top)
        # Continue along rectangle top edge to top-left corner
        .lineTo(x_left, y_top)
        # Close back to start
        .close()
    )

    # --- Extrude the entire sketch ---
    final_result = profile.extrude(extrude_amt)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00681760/gpt_generated.stl")