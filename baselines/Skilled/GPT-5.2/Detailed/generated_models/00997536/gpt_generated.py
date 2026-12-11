
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    cyl_d = 0.988192
    cyl_h = 0.75

    oct_d = 0.79436  # interpreted as across-vertices diameter (circumdiameter)
    oct_sides = 8
    oct_radius = oct_d / 2.0

    # --- Base cylinder (sketch circle then extrude) ---
    base = (
        cq.Workplane("XY")
        .circle(cyl_d / 2.0)
        .extrude(cyl_h)
    )

    # --- Octagonal through-hole (sketch polygon on top face then cut through) ---
    result = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .polygon(oct_sides, 2.0 * oct_radius)  # polygon(diameter) uses circumdiameter
        .cutThruAll()
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997536/gpt_generated.stl")