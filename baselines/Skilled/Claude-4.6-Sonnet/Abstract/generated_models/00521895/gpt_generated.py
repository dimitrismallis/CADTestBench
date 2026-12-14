
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 80.0
    rect_width  = 50.0
    rect_height = 10.0

    cyl_outer_radius = 12.0
    cyl_inner_radius =  8.0
    cyl_height       = 20.0  # taller than the base so it protrudes

    # --- Base rectangular block ---
    base = (
        cq.Workplane("XY")
        .rect(rect_length, rect_width)
        .extrude(rect_height)
    )

    # --- Hollow cylinder (tube) centered on top of the base ---
    # Build the annular (ring) profile and extrude it
    hollow_cylinder = (
        cq.Workplane("XY")
        .workplane(offset=rect_height)   # start at the top face of the base
        .circle(cyl_outer_radius)        # outer circle
        .circle(cyl_inner_radius)        # inner circle (creates a ring profile)
        .extrude(cyl_height)
    )

    # --- Combine base and hollow cylinder ---
    final_result = base.union(hollow_cylinder)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00521895/gpt_generated.stl")