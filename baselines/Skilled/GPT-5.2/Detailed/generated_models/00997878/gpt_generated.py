
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    L = 0.448905   # overall length (X)
    W = 0.75       # overall width  (Y)
    H = 0.136861   # extrusion depth (Z)

    hole_L = 0.328467
    hole_W = 0.229927
    gap = 0.104015  # space between holes (edge-to-edge along X)

    # Rounded corner radius for the holes (not specified; choose a reasonable value)
    hole_r = min(hole_L, hole_W) * 0.12

    # Hole center positions along X so that the gap between holes is as specified
    x_offset = (gap + hole_L) / 2.0

    # --- Build ---
    base = cq.Workplane("XY").rect(L, W)

    # Create two rounded-rectangle holes, symmetric about Y axis (vertical centerline)
    holes = (
        cq.Sketch()
        .push([( -x_offset, 0.0), ( x_offset, 0.0)])
        .rect(hole_L, hole_W)
        .vertices()
        .fillet(hole_r)
        .assemble()
    )

    final_result = (
        cq.Workplane("XY")
        .placeSketch(cq.Sketch().rect(L, W).assemble(), holes)  # base + subtractive holes sketch below
    )

    # The Sketch API defaults to additive; make holes subtractive by placing them with mode="s"
    # Easiest: extrude base, then cut holes from top face.
    final_result = (
        cq.Workplane("XY")
        .rect(L, W)
        .extrude(H)
        .faces(">Z").workplane()
        .pushPoints([(-x_offset, 0.0), (x_offset, 0.0)])
        .rect(hole_L, hole_W)
        .vertices()
        .fillet(hole_r)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997878/gpt_generated.stl")