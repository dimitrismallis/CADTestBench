
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    cyl_radius = 20.0
    cyl_height = 30.0

    # Regular octagon size (defined by circumradius: center to vertex)
    oct_circumradius = 8.0

    # --- Base cylinder ---
    base = (
        cq.Workplane("XY")
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # --- Octagonal through-hole (cut) ---
    # Create a regular octagon on the top face and cut through all
    final_result = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .polygon(8, 2 * oct_circumradius)  # polygon() takes circumscribed diameter
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997536/gpt_generated.stl")