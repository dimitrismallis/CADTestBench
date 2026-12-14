
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    length = 80.0   # shared long dimension (edge of connection)
    width  = 40.0   # extent away from the shared edge
    height = 3.0    # marginal extrusion thickness

    # Floor plate: lies in XY, extruded +Z
    floor = (
        cq.Workplane("XY")
        .rect(length, width, centered=False)   # corner at (0,0)
        .extrude(height)
    )

    # Wall plate: lies in XZ, extruded +Y
    # Shares the elongated edge along the X axis at y=0, z=height
    wall = (
        cq.Workplane("XZ", origin=(0, 0, height))
        .rect(length, width, centered=False)   # corner at (0,height) in XZ
        .extrude(height)                       # extrude along +Y
    )

    final_result = floor.union(wall)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00002221/gpt_generated.stl")