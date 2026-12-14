
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    length = 60.0   # X size
    width  = 40.0   # Y size
    height = 6.0    # "marginal" extrusion thickness

    hole_d = 4.0
    edge_margin = 6.0  # distance from top/right edges to hole center

    # --- Base solid: sketch rectangle then extrude ---
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # --- Hole in the top-right corner (near +X, +Y) on the top face ---
    hole = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(length / 2 - edge_margin, width / 2 - edge_margin)
        .hole(hole_d)
    )

    final_result = hole
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00672352/gpt_generated.stl")