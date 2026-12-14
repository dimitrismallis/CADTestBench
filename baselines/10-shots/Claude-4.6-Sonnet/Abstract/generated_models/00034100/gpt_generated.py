
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rectangle dimensions
    rect_w = 80   # mm, along X
    rect_d = 50   # mm, along Y
    rect_h = 30   # mm, height (Z)

    # Circular hole parameters
    hole_r = 10   # mm radius
    hole_depth = rect_h  # through the full height

    # Slit parameters
    slit_thickness = 0.8  # mm, wire-cutter thin slit

    # Step 1: Create the rectangular block
    block = (
        cq.Workplane("XY")
        .rect(rect_w, rect_d)
        .extrude(rect_h)
    )

    # Step 2: Create the circular hole at the midpoint (center) of the top face,
    # negatively extruded (drilled) through the block
    block = (
        block
        .faces(">Z").workplane()
        .circle(hole_r)
        .cutBlind(-hole_h := rect_h)
    )

    # Step 3: Create a thin slit from the top of the circular hole to the
    # shorter edge (+X face) of the rectangle.
    # The slit runs from x=0 (center, edge of hole) to x=+rect_w/2 (short edge),
    # is slit_thickness wide in Y, and goes from the top face down through the block.
    #
    # The slit starts at the edge of the circle (x = hole_r) and goes to x = rect_w/2.
    slit_length = rect_w / 2 - hole_r  # from circle edge to short face
    slit_center_x = hole_r + slit_length / 2  # center of slit in X

    slit = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(slit_center_x, 0, rect_h))
        .rect(slit_length, slit_thickness)
        .extrude(rect_h)   # extrude downward by cutting
    )

    # Cut the slit from the block
    result = block.cut(slit)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00034100/gpt_generated.stl")