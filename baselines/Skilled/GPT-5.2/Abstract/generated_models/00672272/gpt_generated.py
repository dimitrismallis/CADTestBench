
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    L = 160.0          # length of long rectangle (X)
    W = 40.0           # width of long rectangle (Y)
    T = 6.0            # small extrusion thickness (Z)

    # Two small squares:
    sq_w = W           # same width as the rectangle (in Y)
    sq_len = L / 16.0  # "1/16 length" (in X)
    sq_h = T / 3.0     # "1/3 the extrusion" (in Z)

    # --- Base long rectangular solid ---
    base = cq.Workplane("XY").rect(L, W).extrude(T)

    # --- Two small "squares" (actually W x (L/16) rectangles) connected to centers of short edges ---
    # Place them on the top face, centered on the short edges (x = +/- L/2, y = 0),
    # and extrude upward by sq_h.
    tabs = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints([(L/2.0, 0.0), (-L/2.0, 0.0)])
        .rect(sq_len, sq_w)
        .extrude(sq_h, combine=True)
    )

    final_result = tabs
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00672272/gpt_generated.stl")