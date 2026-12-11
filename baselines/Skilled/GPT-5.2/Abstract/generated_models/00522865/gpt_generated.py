
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # Base block
    L = 80.0   # length in X
    W = 50.0   # width in Y
    H = 8.0    # extrusion in Z ("slightly extrude")

    # Center hollow (pocket) - half size of original in X and Y
    pocket_L = L * 0.5
    pocket_W = W * 0.5
    pocket_depth = H * 0.6  # not thru; a hollow pocket

    # Top minimal block - 3/4 size, 1/4 height of original
    top_L = L * 0.75
    top_W = W * 0.75
    top_H = H * 0.25

    # Tiny rectangles on top of the second shape
    tiny_L = L * 0.08
    tiny_W = W * 0.06
    tiny_H = top_H * 0.8

    # Positioning:
    # "either side of the second shape's first line of symmetry" -> left/right of X symmetry line
    x_offset = top_L * 0.25
    # "slightly below its second line of symmetry" -> a bit below Y=0 (negative Y)
    y_offset = -top_W * 0.15

    # --- Model ---
    base = cq.Workplane("XY").rect(L, W).extrude(H)

    # Center rectangular hollow (pocket)
    base = (
        base.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .rect(pocket_L, pocket_W)
        .cutBlind(-pocket_depth)
    )

    # Top minimal extruded rectangle, centered
    top = (
        base.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .rect(top_L, top_W)
        .extrude(top_H)
    )

    # Two tiny rectangles on top of the second shape
    top = (
        top.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .pushPoints([(-x_offset, y_offset), (x_offset, y_offset)])
        .rect(tiny_L, tiny_W)
        .extrude(tiny_H)
    )

    final_result = top
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00522865/gpt_generated.stl")