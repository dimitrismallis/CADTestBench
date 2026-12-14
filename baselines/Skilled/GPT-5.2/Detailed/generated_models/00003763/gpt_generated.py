
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    h1 = 0.248985
    d1 = 0.192096

    h2 = 0.220645
    d2 = 0.13302

    h3 = 0.070261
    d3 = 0.250707

    hole_d = 0.098666
    total_len = 0.539891  # as specified

    r1 = d1 / 2.0
    r2 = d2 / 2.0
    r3 = d3 / 2.0
    hole_r = hole_d / 2.0

    # Build three coaxial cylinders stacked along +Z:
    # Cylinder 1: from z=0 to z=h1
    # Cylinder 2: from z=h1 to z=h1+h2
    # Cylinder 3: from z=h1+h2 to z=h1+h2+h3
    body = (
        cq.Workplane("XY")
        .circle(r1).extrude(h1)
        .faces(">Z").workplane()
        .circle(r2).extrude(h2)
        .faces(">Z").workplane()
        .circle(r3).extrude(h3)
    )

    # Through hole centered on axis, cutting through the entire assembly length
    # Start the cutting cylinder at z=0 and extrude to total_len.
    hole = cq.Workplane("XY").circle(hole_r).extrude(total_len)

    final_result = body.cut(hole)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00003763/gpt_generated.stl")