
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_size = 80.0       # outer square side length
    inner_size = 72.0       # inner square side length (wall thickness = 4mm each side)
    height = 30.0           # extrusion height
    outer_radius = 8.0      # corner fillet radius for outer square
    inner_radius = 5.0      # corner fillet radius for inner square
    wall_thickness = (outer_size - inner_size) / 2  # 4mm walls

    # --- Outer shell: rounded square extruded upward ---
    outer = (
        cq.Workplane("XY")
        .sketch()
        .rect(outer_size, outer_size)
        .vertices()
        .fillet(outer_radius)
        .finalize()
        .extrude(height)
    )

    # --- Inner cavity: slightly smaller rounded square, cut from top face ---
    result = (
        outer
        .faces(">Z")
        .workplane()
        .sketch()
        .rect(inner_size, inner_size)
        .vertices()
        .fillet(inner_radius)
        .finalize()
        .extrude(height, combine="cut")
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997753/gpt_generated.stl")