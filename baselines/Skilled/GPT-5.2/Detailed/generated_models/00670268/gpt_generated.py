
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    h1 = 0.75
    d1 = 0.470339
    r1 = d1 / 2.0

    h2 = 0.082627
    d2 = 0.152542
    r2 = d2 / 2.0

    h3 = 0.190678
    d3 = 0.075981
    r3 = d3 / 2.0

    padding_from_edge = 0.247881  # from outer edge of cylinder 1

    # Place the small cylinders on the +Z base of the large cylinder.
    # "Slightly below the center" interpreted as an offset in -Y direction.
    # Padding is interpreted radially from the outer edge toward the center.
    radial_from_center = max(r1 - padding_from_edge, 0.0)
    x_off = 0.0
    y_off = -radial_from_center

    # --- Build model ---
    base = cq.Workplane("XY").cylinder(h1, r1)

    # Add 2nd cylinder on top face, offset in Y
    with_second = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(x_off, y_off)
        .cylinder(h2, r2, centered=(True, True, False))  # start at the face, protrude +Z
    )

    # Add 3rd cylinder concentric with 2nd, also protruding outward (+Z)
    with_third = (
        with_second
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(x_off, y_off)
        .cylinder(h3, r3, centered=(True, True, False))
    )

    # Rotate entire assembly by -90 degrees about Y axis
    final_result = with_third.rotate((0, 0, 0), (0, 1, 0), -90)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00670268/gpt_generated.stl")