
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    L = 1.0      # length (X)
    W = 0.1      # width  (Y)
    H = 1.25     # height (Z)

    # "Extrude this rectangle slightly" -> make the prism a tiny bit taller
    extra_extrude = 0.02
    H_total = H + extra_extrude

    # Hole (rectangular cut)
    hole_L = 0.5
    hole_W = 0.1     # matches prism width
    hole_H = 0.075

    bottom_padding = 0.25  # from base of prism to bottom of hole

    # Translation for visualization
    tx, ty, tz = (0.2, 0.0, 0.1)

    # --- Base solid: rectangular prism made by extruding a rectangle ---
    base = (
        cq.Workplane("XY")
        .rect(L, W)
        .extrude(H_total)
    )

    # --- Rectangular hole: centered in X/Y, located near bottom with padding ---
    # Cut a box-shaped pocket from the bottom face upward.
    # Place the sketch on the bottom face and offset the workplane up to the hole bottom.
    result = (
        base
        .faces("<Z").workplane(centerOption="CenterOfMass")
        .workplane(offset=bottom_padding)
        .rect(hole_L, hole_W)
        .cutBlind(hole_H)
        .translate((tx, ty, tz))
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00521025/gpt_generated.stl")