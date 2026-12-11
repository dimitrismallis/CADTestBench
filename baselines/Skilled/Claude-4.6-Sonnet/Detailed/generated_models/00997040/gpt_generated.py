
import cadquery as cq

Looking at the description carefully:

- Base rectangle: width=0.75, height=0.0018
- Square 1: side=0.021, bottom-right aligns with top-right of rectangle, bottom-left aligns with center-x of rectangle
- Square 2: side=0.0192, bottom-right aligns with top-right of square 1
- The shape is closed and extruded to depth=0.84

Let me trace the vertices to build a closed profile:

- Rectangle: from (0,0) to (0.75, 0.0018)
- Square 1: bottom-right at (0.75, 0.0018), bottom-left at (0.375, 0.0018) → top-right at (0.75, 0.0018+0.021), top-left at (0.375, 0.0018+0.021)
- Square 2: bottom-right at (0.75, 0.0018+0.021), side=0.0192 → bottom-left at (0.75-0.0192, 0.0018+0.021), top-right at (0.75, 0.0018+0.021+0.0192), top-left at (0.75-0.0192, 0.0018+0.021+0.0192)

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Key dimensions
    rect_width  = 0.75
    rect_height = 0.0018

    sq1_side = 0.021
    sq2_side = 0.0192

    # Derived coordinates
    # Rectangle corners (bottom-left at origin)
    r_x0, r_y0 = 0.0,       0.0
    r_x1, r_y1 = rect_width, rect_height

    # Square 1:
    # bottom-right = top-right of rectangle = (0.75, 0.0018)
    # bottom-left  = (rect_width/2, rect_height) = (0.375, 0.0018)
    s1_br_x = rect_width          # 0.75
    s1_br_y = rect_height         # 0.0018
    s1_bl_x = rect_width / 2.0   # 0.375
    s1_bl_y = rect_height         # 0.0018
    s1_tr_x = s1_br_x             # 0.75
    s1_tr_y = s1_br_y + sq1_side  # 0.0018 + 0.021 = 0.0228
    s1_tl_x = s1_bl_x             # 0.375
    s1_tl_y = s1_bl_y + sq1_side  # 0.0228

    # Square 2:
    # bottom-right = top-right of square 1 = (0.75, 0.0228)
    # side = 0.0192, so bottom-left = (0.75 - 0.0192, 0.0228)
    s2_br_x = s1_tr_x             # 0.75
    s2_br_y = s1_tr_y             # 0.0228
    s2_bl_x = s2_br_x - sq2_side  # 0.75 - 0.0192 = 0.7308
    s2_bl_y = s2_br_y             # 0.0228
    s2_tr_x = s2_br_x             # 0.75
    s2_tr_y = s2_br_y + sq2_side  # 0.0228 + 0.0192 = 0.042
    s2_tl_x = s2_bl_x             # 0.7308
    s2_tl_y = s2_bl_y + sq2_side  # 0.042

    # Build closed polyline (counter-clockwise from bottom-left of rectangle)
    

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997040/gpt_generated.stl")