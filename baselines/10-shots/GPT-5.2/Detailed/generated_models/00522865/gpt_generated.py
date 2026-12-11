
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    base_L = 1.5
    base_W = 1.2
    base_H = 0.147638

    pocket_L = 0.975
    pocket_W = 0.675
    pocket_depth = 0.11811

    top2_L = 1.25274
    top2_W = 0.982742
    top2_H = 0.041339

    top3_L = 0.059055
    top3_W = 0.11811
    top3_H = 0.088583

    # Placement offsets for the 3rd rectangles relative to the 2nd rectangle edges
    dist_from_end = 0.390573   # from end along length direction (X)
    dist_from_side = 0.314204  # from side along width direction (Y)

    # Build base
    base = cq.Workplane("XY").box(base_L, base_W, base_H, centered=True)

    # Cut central pocket from the top face downwards
    base = (
        base.faces(">Z")
        .workplane()
        .rect(pocket_L, pocket_W)
        .cutBlind(-pocket_depth)
    )

    # Add second rectangle centered on top of base
    top2 = (
        cq.Workplane("XY")
        .workplane(offset=base_H / 2.0)
        .box(top2_L, top2_W, top2_H, centered=True)
    )

    # Compute center positions for the third rectangles on top of the second rectangle
    # "0.390573 from the end" interpreted as distance from the X edge to the rectangle's X edge.
    # So center X offset = (top2_L/2 - dist_from_end - top3_L/2)
    x_off = (top2_L / 2.0) - dist_from_end - (top3_L / 2.0)
    y_off = (top2_W / 2.0) - dist_from_side - (top3_W / 2.0)

    z_top2_top = base_H / 2.0 + top2_H  # absolute Z of top surface of second rectangle

    third1 = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(x_off, y_off, z_top2_top + top3_H / 2.0))
        .box(top3_L, top3_W, top3_H, centered=True)
    )

    # Mirror on opposite side of the second rectangle (across the YZ plane -> x changes sign)
    third2 = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(-x_off, y_off, z_top2_top + top3_H / 2.0))
        .box(top3_L, top3_W, top3_H, centered=True)
    )

    # Union assembly
    result = base.union(top2).union(third1).union(third2)

    # Translate so base is centered vertically at its half height:
    # move the whole assembly up by base_H/2 so the base spans Z=[0, base_H]
    result = result.translate((0, 0, base_H / 2.0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00522865/gpt_generated.stl")