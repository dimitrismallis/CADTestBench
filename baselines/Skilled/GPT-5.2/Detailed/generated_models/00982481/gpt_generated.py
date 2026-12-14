
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    cyl_h1 = 0.681818
    cyl_d1 = 0.681818
    cyl_r1 = cyl_d1 / 2.0

    cyl_h2 = 0.252273
    cyl_d2 = 1.5
    cyl_r2 = cyl_d2 / 2.0

    # --- Model ---
    # Base cylinder, sitting on the XY plane (bottom at Z=0)
    base = cq.Workplane("XY").circle(cyl_r1).extrude(cyl_h1)

    # Larger circle placed on/near the top of the base cylinder, then extruded upward
    top_segment = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(cyl_r2)
        .extrude(cyl_h2)
    )

    final_result = top_segment
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00982481/gpt_generated.stl")