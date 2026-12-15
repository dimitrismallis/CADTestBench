
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 80.0   # along X
    rect_width  = 40.0   # along Y
    rect_height = 20.0   # along Z

    hole_radius   = 10.0
    hole_center_x =  0.0   # midpoint of rectangle in X
    hole_center_y =  0.0   # midpoint of rectangle in Y

    slit_width    =  1.0   # thin wire-cutter slit thickness
    # The slit runs from the top of the circular hole (y = hole_radius)
    # to the +Y shorter edge (y = rect_width/2), cutting all the way through Z.

    # --- Step 1: Base rectangular block ---
    result = cq.Workplane("XY").box(rect_length, rect_width, rect_height)

    # --- Step 2: Circular hole through the block (along Z) ---
    result = (
        result
        .faces(">Z").workplane()
        .center(hole_center_x, hole_center_y)
        .circle(hole_radius)
        .cutThruAll()
    )

    # --- Step 3: Thin slit from top of circular hole to the +Y shorter edge ---
    # The slit occupies:
    #   X: -slit_width/2  to  +slit_width/2  (centred on X midpoint)
    #   Y: hole_radius    to  rect_width/2    (from top of hole to +Y edge)
    #   Z: full height (cut through all)
    #
    # We build the slit as a box cutter.  Its centre in Y is:
    slit_y_start  = hole_radius                  # where the circle ends
    slit_y_end    = rect_width / 2.0             # +Y face of the block
    slit_y_length = slit_y_end - slit_y_start    # length of the slit in Y
    slit_y_center = slit_y_start + slit_y_length / 2.0

    slit_cutter = (
        cq.Workplane("XY")
        .center(hole_center_x, slit_y_center)
        .box(slit_width, slit_y_length, rect_height + 2)   # +2 ensures clean cut
    )

    result = result.cut(slit_cutter)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00034100/gpt_generated.stl")