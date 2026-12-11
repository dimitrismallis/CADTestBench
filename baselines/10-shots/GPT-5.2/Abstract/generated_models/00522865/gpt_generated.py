
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Base rectangle
    L = 80.0   # length in X
    W = 50.0   # width in Y
    H = 8.0    # "slight" extrusion height

    # Center hollow (pocket): half size of original in X and Y
    pocket_L = 0.5 * L
    pocket_W = 0.5 * W
    pocket_depth = 0.6 * H  # not specified; make a visible hollow without going through

    # Top (second) rectangle: 3/4 size and 1/4 extrusion of original
    top_L = 0.75 * L
    top_W = 0.75 * W
    top_H = 0.25 * H

    # Two tiny rectangles on top of the second shape
    tiny_L = 0.12 * L
    tiny_W = 0.08 * W
    tiny_H = 0.25 * top_H  # very small extrusion

    # Positioning:
    # "either side of the second shape's first line of symmetry" -> offset in X from center
    # "slightly below its second line of symmetry" -> small negative Y offset from center
    x_offset = 0.30 * top_L
    y_offset = -0.15 * top_W

    # --- Build model ---
    base = cq.Workplane("XY").rect(L, W).extrude(H)

    # Center rectangular hollow in the base
    base = (
        base.faces(">Z")
        .workplane()
        .rect(pocket_L, pocket_W)
        .cutBlind(-pocket_depth)
    )

    # Top centered minimally extruded rectangle
    top = (
        cq.Workplane("XY")
        .workplane(offset=H)
        .rect(top_L, top_W)
        .extrude(top_H)
    )

    # Two tiny rectangles on top of the second shape
    tiny = (
        cq.Workplane("XY")
        .workplane(offset=H + top_H)
        .pushPoints([(x_offset, y_offset), (-x_offset, y_offset)])
        .rect(tiny_L, tiny_W)
        .extrude(tiny_H)
    )

    final_result = base.union(top).union(tiny)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00522865/gpt_generated.stl")