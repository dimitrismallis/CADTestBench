
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    cyl_radius = 20.0       # full cylinder radius
    cyl_height = 60.0       # full cylinder height

    # Cut dimensions: ~1/4 of length and diameter
    cut_radius = cyl_radius / 4.0   # 1/4 of diameter => 1/4 of radius
    cut_height = cyl_height / 4.0   # 1/4 of height

    # --- Build the base cylinder ---
    base = (
        cq.Workplane("XY")
        .cylinder(cyl_height, cyl_radius)
    )

    # --- Define the cutting cylinder ---
    # Place the cutting cylinder at the top of the base cylinder,
    # offset so it removes a quarter-sized chunk from the top surface.
    # We position it so it sits at the edge of the top face.
    cut_offset_x = cyl_radius - cut_radius  # offset toward the edge

    cutter = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(cut_offset_x, 0, cyl_height / 2.0 - cut_height / 2.0))
        .cylinder(cut_height, cut_radius)
    )

    # --- Subtract the cutter from the base ---
    result = base.cut(cutter)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00001615/gpt_generated.stl")