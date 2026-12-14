
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as provided) ---
    plate_len = 0.231564
    plate_wid = 0.028954
    plate_h   = 0.926255

    hole_len = 0.12897
    hole_h   = 0.479215  # interpreted as the hole's size along the plate's height direction (Z)
    bottom_gap = 0.005463

    translate_vec = (-0.050509, -0.014477, 0.286873)

    # --- Base plate: rectangle on XY, extrude +Z ---
    plate = cq.Workplane("XY").rect(plate_len, plate_wid).extrude(plate_h)

    # --- Rectangular hole: cut a vertical slot (constant across Y) ---
    # Create a workplane on the front face (XZ plane), then sketch a rectangle in XZ
    # positioned so its bottom is bottom_gap above the plate bottom.
    z_center = bottom_gap + hole_h / 2.0
    hole_cut = (
        plate
        .faces("<Y").workplane(centerOption="CenterOfMass")
        .center(0, z_center)                 # workplane axes: X (horizontal), Z (vertical)
        .rect(hole_len, hole_h)
        .cutThruAll()                        # cut through the full thickness (Y direction)
    )

    # --- Final placement translation ---
    final_result = hole_cut.translate(translate_vec)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00684686/gpt_generated.stl")