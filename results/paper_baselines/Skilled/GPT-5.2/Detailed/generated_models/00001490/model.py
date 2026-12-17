
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    height = 0.48649
    radius = 0.75
    cutout_diameter = 0.243243243243244

    # --- Model ---
    final_result = (
        cq.Workplane("XY")
        .cylinder(height, radius)
        .faces(">Z")
        .workplane()
        .hole(cutout_diameter)  # through-hole by default
    )

    return final_result

final_result = create_cad()
