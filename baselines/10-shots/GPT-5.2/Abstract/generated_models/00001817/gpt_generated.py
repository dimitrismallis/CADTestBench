
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    top_length = 120.0   # X size of tabletop
    top_width  = 80.0    # Y size of tabletop
    top_thk    = 6.0     # Z thickness of tabletop

    leg_size   = 10.0    # square leg cross-section
    leg_height = 70.0    # leg length downward from tabletop bottom

    # --- Tabletop (centered on origin) ---
    top = cq.Workplane("XY").box(top_length, top_width, top_thk, centered=True)

    # --- Legs: extrude 4 squares from the bottom face corners downward ---
    legs = (
        top.faces("<Z").workplane()
        # construction rectangle to locate the 4 corner points
        .rect(top_length - leg_size, top_width - leg_size, forConstruction=True)
        .vertices()
        .rect(leg_size, leg_size)
        .extrude(-leg_height)
    )

    final_result = legs
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00001817/gpt_generated.stl")