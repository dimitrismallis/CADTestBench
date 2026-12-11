
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    cyl_radius = 10.0
    cyl_height = 30.0

    big_circle_radius = 16.0  # larger than cylinder radius
    big_circle_extrude = 6.0
    z_offset_from_top = 2.0   # place sketch plane slightly below the top face

    # --- Model ---
    # Base cylinder (extruded from a circle)
    base = (
        cq.Workplane("XY")
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # Larger circle near the top of the cylinder, then extrude (fused)
    final_result = (
        base
        .faces(">Z")
        .workplane(offset=-z_offset_from_top)
        .circle(big_circle_radius)
        .extrude(big_circle_extrude, combine=True)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00982481/gpt_generated.stl")