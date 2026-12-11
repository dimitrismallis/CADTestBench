
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_width = 0.75        # length along X
    rect_height = 0.664347   # length along Y
    extrude_depth = 0.664347 # extrusion depth along Z

    # Trapezoid dimensions
    trap_height = 0.374227   # extends in Y beyond the rectangle
    trap_long_base = 0.562673  # longer base (attached to rectangle end)
    trap_short_base = 0.280836 # shorter base (top of trapezoid)

    # The rectangle occupies X: [0, rect_width], Y: [0, rect_height]
    # The trapezoid's longer base attaches to the top edge of the rectangle (Y = rect_height)
    # The longer base is centered or aligned - let's center it on the rectangle width
    # Rectangle center X = rect_width / 2 = 0.375
    # Trapezoid longer base centered: X from (0.375 - trap_long_base/2) to (0.375 + trap_long_base/2)
    
    rect_x0 = 0.0
    rect_x1 = rect_width       # 0.75
    rect_y0 = 0.0
    rect_y1 = rect_height      # 0.664347

    cx = rect_width / 2.0      # 0.375

    # Trapezoid longer base (bottom of trapezoid, attached to top of rectangle)
    trap_long_x0 = cx - trap_long_base / 2.0   # 0.375 - 0.281336 = 0.093664
    trap_long_x1 = cx + trap_long_base / 2.0   # 0.375 + 0.281336 = 0.656336

    # Trapezoid shorter base (top of trapezoid)
    # Right trapezoid: one side is vertical, other side is slanted
    # Let's place the right angle at the left side
    # Left side: vertical, so short base left = trap_long_x0
    trap_short_x0 = trap_long_x0
    trap_short_x1 = trap_long_x0 + trap_short_base

    trap_y0 = rect_y1                          # 0.664347
    trap_y1 = rect_y1 + trap_height            # 0.664347 + 0.374227 = 1.038574

    # Build the combined profile as a closed polygon
    # Points going around the combined shape (rectangle + trapezoid):
    # Start at bottom-left of rectangle, go clockwise
    points = [
        (rect_x0, rect_y0),       # bottom-left of rectangle
        (rect_x1, rect_y0),       # bottom-right of rectangle
        (rect_x1, rect_y1),       # top-right of rectangle
        (trap_long_x1, rect_y1),  # right end of trapezoid long base
        (trap_short_x1, trap_y1), # top-right of trapezoid (slanted side)
        (trap_short_x0, trap_y1), # top-left of trapezoid (vertical side top)
        (trap_long_x0, rect_y0),  # ... wait, need to close properly
    ]

    # Let me reconsider the polygon carefully:
    # Rectangle: (0,0) -> (0.75,0) -> (0.75, 0.664347) -> (0, 0.664347) -> back
    # Trapezoid attaches at top of rectangle, between trap_long_x0 and trap_long_x1
    # The combined outline:
    points = [
        (rect_x0, rect_y0),           # 0: bottom-left rect
        (rect_x1, rect_y0),           # 1: bottom-right rect
        (rect_x1, rect_y1),           # 2: top-right rect
        

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00675498/gpt_generated.stl")