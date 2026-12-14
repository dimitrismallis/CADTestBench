
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    length = 60.0
    width = 40.0
    thickness = 5.0  # "marginal" extrusion

    hole_d = 4.0
    edge_margin = 5.0  # distance from top/right edges

    # Base rectangular solid from a rectangle sketch, then extrude
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(thickness)
    )

    # Hole near the top-right corner (on the top face)
    result = (
        base
        .faces(">Z").workplane()
        .pushPoints([(length / 2 - edge_margin, width / 2 - edge_margin)])
        .hole(hole_d)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00672352/gpt_generated.stl")