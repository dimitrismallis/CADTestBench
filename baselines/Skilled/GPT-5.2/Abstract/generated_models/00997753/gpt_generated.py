
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    outer_size = 120.0      # outer square side length
    outer_r = 12.0          # outer corner radius
    height = 40.0           # mold height (extrusion distance)

    wall = 4.0              # wall thickness (controls inner size)
    inner_size = outer_size - 2.0 * wall
    inner_r = max(outer_r - wall, 1.0)  # keep a reasonable inner radius

    # --- Build outer body: rounded square extruded up ---
    outer = (
        cq.Workplane("XY")
        .rect(outer_size, outer_size)
        .vertices()
        .fillet(outer_r)
        .extrude(height)
    )

    # --- Cut inner cavity: smaller rounded square on top face, cut down same height ---
    final_result = (
        outer
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .rect(inner_size, inner_size)
        .vertices()
        .fillet(inner_r)
        .cutBlind(-height)  # negative direction from top face workplane
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997753/gpt_generated.stl")