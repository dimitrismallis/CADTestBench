
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    big_radius = 20.0       # radius of the two large overlapping circles
    small_radius = 12.0     # radius of the two small cutout circles
    offset = 15.0           # horizontal offset between circle centers
    thickness = 5.0         # extrusion thickness

    # --- Build the outer profile using two overlapping circles ---
    # We'll use the Sketch API to union two circles
    outer_sketch = (
        cq.Sketch()
        .push([(-offset / 2, 0)])
        .circle(big_radius, mode="a")
        .reset()
        .push([(offset / 2, 0)])
        .circle(big_radius, mode="a")
        .reset()
    )

    # --- Build the inner (cutout) profile using two overlapping circles ---
    inner_sketch = (
        cq.Sketch()
        .push([(-offset / 2, 0)])
        .circle(small_radius, mode="a")
        .reset()
        .push([(offset / 2, 0)])
        .circle(small_radius, mode="a")
        .reset()
    )

    # --- Extrude the outer shape ---
    outer_solid = (
        cq.Workplane("XY")
        .placeSketch(outer_sketch)
        .extrude(thickness)
    )

    # --- Extrude the inner shape (cutter) ---
    inner_solid = (
        cq.Workplane("XY")
        .placeSketch(inner_sketch)
        .extrude(thickness)
    )

    # --- Subtract the inner shape from the outer shape ---
    final_result = outer_solid.cut(inner_solid)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00996457/gpt_generated.stl")