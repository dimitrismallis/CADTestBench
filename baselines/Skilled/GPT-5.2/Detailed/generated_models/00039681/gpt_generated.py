
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    total_h = 0.56371

    h1 = 0.242143
    h2 = 0.321568  # h1 + h2 = 0.563711 (very close to total_h)

    hole_d1 = 0.332143
    hole_d2 = 0.728571

    # Outer diameter is not specified; choose a reasonable value that
    # leaves wall thickness for the larger hole.
    outer_d = 1.0

    # --- Build: two-step pipe (outer cylinder constant, inner bore steps) ---
    # Create the outer body as two stacked cylinders (fused)
    body = (
        cq.Workplane("XY")
        .circle(outer_d / 2.0)
        .extrude(h1)
        .faces(">Z").workplane()
        .circle(outer_d / 2.0)
        .extrude(h2)
    )

    # Cut the smaller bore through the first section only
    body = (
        body
        .faces("<Z").workplane()
        .circle(hole_d1 / 2.0)
        .cutBlind(h1)
    )

    # Cut the larger bore through the second section only (from the top down)
    body = (
        body
        .faces(">Z").workplane()
        .circle(hole_d2 / 2.0)
        .cutBlind(h2)
    )

    final_result = body
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00039681/gpt_generated.stl")