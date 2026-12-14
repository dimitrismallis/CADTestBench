
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    outer_side = 40.0   # outer square side length
    wall = 3.0          # wall thickness
    length = 80.0       # extrusion length along Y

    inner_side = outer_side - 2.0 * wall
    if inner_side <= 0:
        raise ValueError("Wall thickness too large; inner_side must be > 0")

    # --- Outer solid: sketch square on XZ plane, extrude along +Y ---
    outer = (
        cq.Workplane("XZ")
        .rect(outer_side, outer_side)
        .extrude(length)  # normal of XZ is +Y
    )

    # --- Inner cut: sketch smaller square on same XZ plane, cut along -Y ---
    # Place the workplane on the +Y end face so a negative extrude cuts back through the body.
    final_result = (
        outer
        .faces(">Y").workplane(centerOption="CenterOfMass")
        .rect(inner_side, inner_side)
        .extrude(-length, combine="cut")
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00037494/gpt_generated.stl")