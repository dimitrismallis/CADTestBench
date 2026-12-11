
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    top_len = 120.0   # table top length (X)
    top_wid = 80.0    # table top width  (Y)
    top_thk = 8.0     # table top thickness (Z)

    leg_size = 10.0   # square leg size
    leg_len = 70.0    # leg length (downwards)

    # --- Table top (rectangle extruded) ---
    top = cq.Workplane("XY").box(top_len, top_wid, top_thk, centered=True)

    # --- Legs: four long extruded squares attached to bottom corners ---
    # Create a workplane on the bottom face of the top, then place 4 squares at the corners
    legs = (
        top.faces("<Z")
        .workplane(centerOption="CenterOfMass")
        .rect(top_len - leg_size, top_wid - leg_size, forConstruction=True)
        .vertices()
        .rect(leg_size, leg_size)
        .extrude(-leg_len, combine=True)
    )

    final_result = legs
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00001817/gpt_generated.stl")