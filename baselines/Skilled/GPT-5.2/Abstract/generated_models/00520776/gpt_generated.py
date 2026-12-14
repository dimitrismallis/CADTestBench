
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    outer_radius = 20.0
    height = 30.0

    hole_radius = 0.5          # very small hole
    hole_depth = height        # cut through entire cylinder

    # --- Model ---
    # 1) Outer circle -> positive extrusion (solid cylinder)
    solid = cq.Workplane("XY").circle(outer_radius).extrude(height)

    # 2) Small inner circle -> negative extrusion (cut a hole)
    final_result = (
        solid
        .faces(">Z").workplane()
        .circle(hole_radius)
        .cutBlind(-hole_depth)   # negative direction from the top face, through the part
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00520776/gpt_generated.stl")