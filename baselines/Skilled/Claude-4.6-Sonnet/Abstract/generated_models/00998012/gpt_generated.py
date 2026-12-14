
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_length = 80.0
    base_width  = 50.0
    base_height = 15.0

    l_height    = 25.0   # extrusion height of the L-shaped block

    # L-shape overall footprint (fits within the base)
    l_outer_x   = 60.0   # total X span of the L
    l_outer_y   = 40.0   # total Y span of the L

    # The "notch" cut out of the L (upper-right corner removed)
    l_notch_x   = 35.0   # width of the notch
    l_notch_y   = 22.0   # height of the notch

    # --- Base rectangular block ---
    base = (
        cq.Workplane("XY")
        .rect(base_length, base_width)
        .extrude(base_height)
    )

    # --- L-shaped profile ---
    # The L is aligned to the lower-left corner of the base.
    # Base is centered at origin, so its lower-left corner is at
    # (-base_length/2, -base_width/2).
    # We'll build the L-shape profile in absolute coordinates on the top face.

    # Corner anchor (lower-left of base top face)
    ox = -base_length / 2.0
    oy = -base_width  / 2.0

    # L-shape vertices (counter-clockwise), absolute XY coords:
    #
    #   (ox, oy+l_outer_y) -------- (ox+l_outer_x-l_notch_x, oy+l_outer_y)
    #          |                                    |
    #          |              (notch cut here)      |
    #          |            (ox+l_outer_x-l_notch_x, oy+l_notch_y)
    #          |                                    |
    #   (ox, oy+l_notch_y)  (ox+l_outer_x, oy+l_notch_y) -- (ox+l_outer_x, oy)
    #          |                                                      |
    #   (ox, oy) ------------------------------------------------ (ox+l_outer_x, oy)
    #
    # Simplified: 6-point L polygon

    p1 = (ox,                           oy)
    p2 = (ox + l_outer_x,               oy)
    p3 = (ox + l_outer_x,               oy + l_notch_y)
    p4 = (ox + l_outer_x - l_notch_x,   oy + l_notch_y)
    p5 = (ox + l_outer_x - l_notch_x,   oy + l_outer_y)
    p6 = (ox,                           oy + l_outer_y)

    l_block = (
        cq.Workplane("XY")
        .workplane(offset=base_height)          # sit on top of the base
        .moveTo(*p1)
        .lineTo(*p2)
        .lineTo(*p3)
        .lineTo(*p4)
        .lineTo(*p5)
        .lineTo(*p6)
        .close()
        .extrude(l_height)
    )

    # --- Combine base + L-block ---
    final_result = base.union(l_block)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00998012/gpt_generated.stl")