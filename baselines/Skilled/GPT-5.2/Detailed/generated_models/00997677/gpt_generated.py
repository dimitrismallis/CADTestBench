
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    base_L = 1.5
    base_W = 0.75
    base_T = 0.034954

    col_L = 0.35911
    col_W = 0.581568
    col_H = 0.699153

    margin = 0.055864  # margin from the base rectangle edge along length direction

    # Column center positions along X (symmetrically placed at each end)
    x_pos = (base_L / 2.0) - margin - (col_L / 2.0)
    col_centers = [(-x_pos, 0.0), (x_pos, 0.0)]

    # --- Build base (centered on origin) ---
    base = cq.Workplane("XY").rect(base_L, base_W).extrude(base_T)

    # --- Add two columns on the top face of the base ---
    part = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints(col_centers)
        .rect(col_L, col_W)
        .extrude(col_H)
    )

    # --- Translate so the base of the columns aligns with the bottom of the base rectangle ---
    # Base bottom is at z = -base_T/2 (since base is centered). Column bases are at z = +base_T/2.
    # Shift down by base_T so column bases move to z = -base_T/2.
    final_result = part.translate((0, 0, -base_T))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997677/gpt_generated.stl")