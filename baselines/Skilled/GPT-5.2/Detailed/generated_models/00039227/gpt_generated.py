
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    cyl_d = 1.27949
    cyl_r = cyl_d / 2.0
    cyl_h = 1.0  # not specified; choose a reasonable default height

    rect_len = 0.787604
    rect_wid = 0.506095

    # --- Model ---
    # Cylinder centered on XY, extruded in +Z
    base = cq.Workplane("XY").circle(cyl_r).extrude(cyl_h)

    # Cut a rectangular through-slot (empty rectangle) centered in the cylinder
    final_result = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .rect(rect_len, rect_wid)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00039227/gpt_generated.stl")