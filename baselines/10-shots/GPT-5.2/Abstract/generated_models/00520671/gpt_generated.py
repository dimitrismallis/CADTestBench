
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    outer_radius = 20.0
    outer_height = 8.0  # "slightly extrude"

    inner_radius = 8.0
    inner_height = 14.0  # taller extrusion for the middle cylinder

    # Small rectangular cut on the right side of the inner cylinder
    cut_width_x = 6.0
    cut_depth_y = 10.0
    cut_height_z = outer_height + 2.0  # ensure it cuts fully through the outer cylinder

    # Place the cut so it sits to the right of the inner cylinder (tangent-ish + small gap)
    gap = 1.0
    cut_center_x = inner_radius + gap + cut_width_x / 2.0

    # --- Build geometry ---
    outer_cyl = cq.Workplane("XY").circle(outer_radius).extrude(outer_height)

    inner_cyl = (
        cq.Workplane("XY")
        .circle(inner_radius)
        .extrude(inner_height)
    )

    # Union the two cylinders (second is centered in the first)
    solid = outer_cyl.union(inner_cyl)

    # Cut a small rectangle from the outer cylinder region, positioned on the right of the inner cylinder
    # We cut from the top face of the outer cylinder downward to guarantee removal through the outer height.
    cut = (
        cq.Workplane("XY")
        .workplane(offset=outer_height)  # top of outer cylinder
        .center(cut_center_x, 0)
        .rect(cut_width_x, cut_depth_y)
        .extrude(-cut_height_z)
    )

    final_result = solid.cut(cut)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00520671/gpt_generated.stl")