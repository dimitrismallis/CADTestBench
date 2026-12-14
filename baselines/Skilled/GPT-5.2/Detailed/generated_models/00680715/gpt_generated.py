
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    height = 0.00656
    outer_d = 1.5
    wall = 0.203459  # subtracted twice from OD to get ID

    inner_d = outer_d - 2.0 * wall
    if inner_d <= 0:
        raise ValueError(f"Computed inner diameter is non-positive: {inner_d}")

    outer_r = outer_d / 2.0
    inner_r = inner_d / 2.0

    # Create ring by extruding along +X (so height is along X)
    ring = (
        cq.Workplane("YZ")              # sketch in YZ so extrusion goes along X
        .circle(outer_r)
        .circle(inner_r)
        .extrude(height)                # extrude along +X
    )

    # Position so the ring's center is at the midpoint of its height (i.e., centered in X)
    # Extrude from the sketch plane creates solid from x=0..height, so shift by -height/2.
    final_result = ring.translate((-height / 2.0, 0, 0))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00680715/gpt_generated.stl")