
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_length = 0.120604   # long side of rectangle
    rect_width  = 0.051687   # short side of rectangle (= trapezoid base)
    extrude_h   = 0.75

    # Trapezoid parameters
    trap_base   = rect_width          # 0.051687  (bottom, attached to rectangle)
    trap_top    = trap_base * 0.5     # top edge (isosceles, narrower)
    trap_height = rect_width * 0.75   # height of the trapezoid leg

    # We will build the combined profile as a single closed wire in the XY plane.
    #
    # Layout (looking down +Z):
    #
    #   Rectangle occupies x in [0, rect_length], y in [0, rect_width]
    #   Trapezoid is attached to the LEFT short edge (x=0),
    #   extending in the -x direction.
    #
    #   Rectangle corners (CCW):
    #     A = (rect_length, 0)
    #     B = (0,           0)          <- bottom-left of rect = bottom-right of trap
    #     C = (0,           rect_width) <- top-left of rect    = top-right of trap
    #     D = (rect_length, rect_width)
    #
    #   Trapezoid (isosceles, base = rect_width along y):
    #     base runs from B=(0,0) to C=(0, rect_width)  [base = rect_width]
    #     top  runs from E to F, centred on the base mid-point
    #     E = (-trap_height, (rect_width - trap_top)/2)
    #     F = (-trap_height, (rect_width + trap_top)/2)
    #
    # Combined outline (CCW):  A -> D -> C -> F -> E -> B -> A

    half_gap = (rect_width - trap_top) / 2.0

    A = (rect_length,  0.0)
    B = (0.0,          0.0)
    C = (0.0,          rect_width)
    D = (rect_length,  rect_width)
    E = (-trap_height, half_gap)
    F = (-trap_height, rect_width - half_gap)

    # Build the closed profile using the Fluent API
    result = (
        cq.Workplane("XY")
        .moveTo(*A)
        .lineTo(*D)
        .lineTo(*C)
        .lineTo(*F)
        .lineTo(*E)
        .lineTo(*B)
        .close()
        .extrude(extrude_h)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670457/gpt_generated.stl")