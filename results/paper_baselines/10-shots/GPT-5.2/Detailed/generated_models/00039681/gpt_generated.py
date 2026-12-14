
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    total_h = 0.56371

    h1 = 0.242143
    h2 = 0.321568  # h1 + h2 = 0.563711 (close to total_h given)

    d_hole1 = 0.332143
    d_hole2 = 0.728571

    r1 = d_hole1 / 2.0
    r2 = d_hole2 / 2.0

    # Outer diameter not specified; choose a reasonable value that exceeds the larger hole
    # so there is material around the hole for both sections.
    outer_d = d_hole2 + 0.20
    ro = outer_d / 2.0

    # First half: annulus with smaller hole, extruded to h1
    first_half = (
        cq.Workplane("XY")
        .circle(ro)
        .circle(r1)
        .extrude(h1)
    )

    # Second half: annulus with larger hole, extruded from the end face of the first half
    second_half = (
        first_half
        .faces(">Z").workplane()
        .circle(ro)
        .circle(r2)
        .extrude(h2)
    )

    final_result = second_half
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00039681/gpt_generated.stl")