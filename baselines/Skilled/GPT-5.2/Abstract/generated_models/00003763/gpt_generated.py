
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    h1 = 30.0
    d1 = 30.0

    h2 = h1
    d2 = 18.0

    h3 = 15.0
    d3 = 40.0

    cut_d = 6.0

    r1, r2, r3 = d1 / 2.0, d2 / 2.0, d3 / 2.0

    # --- Build stacked cylinders along +Z ---
    # Cylinder 1: base at Z=0
    c1 = cq.Workplane("XY").circle(r1).extrude(h1)

    # Cylinder 2: same height, smaller diameter; attached to center of c1 base (Z=0), extending downward
    c2 = cq.Workplane("XY").circle(r2).extrude(-h2)

    # Cylinder 3: shorter, larger diameter; attached to other base of c2 (at Z=-h2), extending further downward
    c3 = cq.Workplane("XY", origin=(0, 0, -h2)).circle(r3).extrude(-h3)

    body = c1.union(c2).union(c3)

    # --- Through cut along the common center axis, spanning all three cylinders ---
    total_span = h1 + h2 + h3
    cut = (
        cq.Workplane("XY", origin=(0, 0, -h2 - h3))
        .circle(cut_d / 2.0)
        .extrude(total_span)
    )

    final_result = body.cut(cut)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00003763/gpt_generated.stl")