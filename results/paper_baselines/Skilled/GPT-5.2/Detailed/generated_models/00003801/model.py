
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as provided) ---
    height = 0.09494
    outer_diameter = 1.5
    hole_diameter = 0.93038

    # --- Model ---
    final_result = (
        cq.Workplane("XY")
        .cylinder(height, outer_diameter / 2.0)
        .faces(">Z").workplane()
        .hole(hole_diameter)  # through-hole (cuts thru all by default for hole())
    )

    return final_result

final_result = create_cad()
