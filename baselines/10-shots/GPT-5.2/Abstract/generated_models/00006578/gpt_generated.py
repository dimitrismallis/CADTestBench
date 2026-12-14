
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    length = 80.0
    width = 60.0
    thickness = 5.0

    hole_diam = 4.0
    edge_margin = 8.0  # distance from each edge to hole center

    final_result = (
        cq.Workplane("XY")
        .box(length, width, thickness)
        .faces(">Z").workplane()
        # construction rectangle defines the 4 hole center points near corners
        .rect(length - 2 * edge_margin, width - 2 * edge_margin, forConstruction=True)
        .vertices()
        .hole(hole_diam)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00006578/gpt_generated.stl")