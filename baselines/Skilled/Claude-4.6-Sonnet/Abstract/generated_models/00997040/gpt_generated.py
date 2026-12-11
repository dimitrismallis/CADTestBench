
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_width  = 100.0          # width of the base thin rectangle
    rect_height = rect_width / 20.0   # 5.0  (1/20th of width)

    sq1_side = rect_width / 2.0  # 50.0  (half the rectangle width)
    sq2_side = sq1_side * 0.8    # 40.0  (slightly smaller than sq1)

    extrude_depth = rect_width * 20.0  # 2000.0

    # --- Coordinate layout (all points in 2D, XY plane) ---
    #
    # Base thin rectangle:
    #   bottom-left  = (0, 0)
    #   bottom-right = (rect_width, 0)
    #   top-right    = (rect_width, rect_height)
    #   top-left     = (0, rect_height)
    #
    # Square 1 (sq1_side = 50):
    #   bottom-right corner coincides with top-right of rectangle → (rect_width, rect_height)
    #   bottom-left  corner on vertical center line of rectangle  → (rect_width/2, rect_height)
    #   top-right    = (rect_width,           rect_height + sq1_side)
    #   top-left     = (rect_width - sq1_side, rect_height + sq1_side)
    #
    # Square 2 (sq2_side = 40):
    #   bottom-right corner coincides with top-right of sq1 → (rect_width, rect_height + sq1_side)
    #   bottom-left  = (rect_width - sq2_side, rect_height + sq1_side)
    #   top-right    = (rect_width,             rect_height + sq1_side + sq2_side)
    #   top-left     = (rect_width - sq2_side,  rect_height + sq1_side + sq2_side)

    # Derived coordinates
    y0 = 0.0
    y1 = rect_height                    # top of base rectangle
    y2 = rect_height + sq1_side         # top of square 1
    y3 = rect_height + sq1_side + sq2_side  # top of square 2

    x_right  = rect_width               # right edge (shared by all)
    x_center = rect_width / 2.0         # center of rectangle = left edge of sq1 bottom
    x_sq2_left = rect_width - sq2_side  # left edge of square 2

    # --- Build the closed profile as a wire using lineTo ---
    # Traverse counter-clockwise starting from bottom-left of rectangle (0, 0):
    #
    #  (0,0) → (rect_width,0)                    bottom of rectangle
    #        → (rect_width, y3)                   right edge all the way up
    #        → (x_sq2_left, y3)                   top of sq2, going left
    #        → (x_sq2_left, y2)                   left side of sq2, going down
    #        → (x_right - sq1_side, y2)           top of sq1, going left  [= (50, y2)]
    #        → (x_right - sq1_side, y1)           left side of sq1, going down [= (50, y1)]
    #        → (0, y1)                             top of rectangle, going left
    #        → (0, 0)                              left side of rectangle, going down (close)

    profile = (
        cq.Workplane("XY")
        .moveTo(0, y0)
        .lineTo(x_right, y0)
        .lineTo(x_right, y3)
        .lineTo(x_sq2_left, y3)
        .lineTo(x_sq2_left, y2)
        .lineTo(x

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997040/gpt_generated.stl")