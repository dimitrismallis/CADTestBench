
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    square_size = 40.0       # side length of the central square
    rect_width  = 6.0        # width of the small rectangles (protrusion depth)
    rect_height = 12.0       # height of the small rectangles (= 2 * rect_width)
    extrude_depth = 5.0      # small extrusion depth

    # Half dimensions for convenience
    hs = square_size / 2.0   # half square side
    rw = rect_width           # rectangle protrusion in X
    rh = rect_height / 2.0   # half rectangle height

    # --- Sketch the top profile on the XY plane ---
    # The profile is a cross-like shape:
    #   Central square from (-hs, -hs) to (hs, hs)
    #   Left  rectangle protruding from x = -hs to x = -(hs + rw), centered on y=0
    #   Right rectangle protruding from x =  hs to x =  (hs + rw), centered on y=0
    #
    # Trace the outline clockwise starting from bottom-left corner of the square:
    #
    #   Bottom-left  (-hs, -hs)
    #   Bottom-right ( hs, -hs)
    #   -> step up to right rect bottom  ( hs, -rh)
    #   -> right rect outer bottom-right (hs+rw, -rh)
    #   -> right rect outer top-right    (hs+rw,  rh)
    #   -> right rect top                ( hs,  rh)
    #   -> top-right corner of square    ( hs,  hs)
    #   -> top-left  corner of square    (-hs,  hs)
    #   -> step down to left rect top    (-hs,  rh)
    #   -> left rect outer top-left      (-(hs+rw),  rh)
    #   -> left rect outer bottom-left   (-(hs+rw), -rh)
    #   -> left rect bottom              (-hs, -rh)
    #   -> back to bottom-left           (-hs, -hs)  [close]

    profile = (
        cq.Workplane("XY")
        .moveTo(-hs, -hs)                   # bottom-left of square
        .lineTo( hs, -hs)                   # bottom edge of square
        .lineTo( hs, -rh)                   # down to right rect bottom-left
        .lineTo( hs + rw, -rh)             # right rect bottom edge
        .lineTo( hs + rw,  rh)             # right rect right edge (up)
        .lineTo( hs,  rh)                   # right rect top edge
        .lineTo( hs,  hs)                   # up to top-right of square
        .lineTo(-hs,  hs)                   # top edge of square
        .lineTo(-hs,  rh)                   # down to left rect top-right
        .lineTo(-(hs + rw),  rh)           # left rect top edge
        .lineTo(-(hs + rw), -rh)           # left rect left edge (down)
        .lineTo(-hs, -rh)                   # left rect bottom edge
        .close()                            # back to bottom-left of square
    )

    # --- Extrude the closed profile ---
    final_result = profile.extrude(extrude_depth)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997065/gpt_generated.stl")