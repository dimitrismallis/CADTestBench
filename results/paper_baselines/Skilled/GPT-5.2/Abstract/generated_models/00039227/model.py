
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    cyl_radius = 20.0
    cyl_height = 30.0

    # "Empty rectangle" interpreted as a rectangular through-cut (a rectangular hole)
    rect_w = 12.0
    rect_h = 8.0

    # --- Model ---
    final_result = (
        cq.Workplane("XY")
        .cylinder(cyl_height, cyl_radius)          # cylinder centered at origin
        .faces(">Z").workplane()                   # sketch on top face
        .rect(rect_w, rect_h)                      # rectangle centered on cylinder axis
        .cutThruAll()                              # cut through entire cylinder
    )

    return final_result

final_result = create_cad()
