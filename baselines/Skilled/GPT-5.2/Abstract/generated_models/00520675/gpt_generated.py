
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    outer_d = 80.0     # outer diameter of annulus
    inner_d = 60.0     # inner diameter of annulus (hole)
    height  = 40.0     # extrusion height
    cap_t   = 2.0      # thickness of bottom "closing" disk

    outer_r = outer_d / 2.0
    inner_r = inner_d / 2.0

    # --- Annulus sketch and extrusion (a tube) ---
    tube = (
        cq.Workplane("XY")
        .circle(outer_r)
        .circle(inner_r)
        .extrude(height)
    )

    # --- Bottom closing circle (disk) ---
    # Create a solid disk on the bottom face and fuse it to the tube.
    cap = (
        tube
        .faces("<Z")
        .workplane(centerOption="CenterOfMass")
        .circle(outer_r)
        .extrude(cap_t, combine=True)
    )

    final_result = cap
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00520675/gpt_generated.stl")