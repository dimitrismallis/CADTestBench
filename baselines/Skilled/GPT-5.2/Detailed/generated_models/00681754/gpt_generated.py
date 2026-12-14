
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 1.09115
    width = 1.5
    height = 0.361568

    cyl_diam = 0.427203
    cyl_height = 0.271176
    cyl_radius = cyl_diam / 2.0

    # --- Base block: sketch rectangle on XY and extrude up ---
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # --- Cylinder on top face: sketch centered circle and extrude up ---
    final_result = (
        base
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00681754/gpt_generated.stl")