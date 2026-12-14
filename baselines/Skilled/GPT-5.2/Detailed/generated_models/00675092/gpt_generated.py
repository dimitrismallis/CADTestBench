
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given in prompt)
    base = 0.75       # along Z in the ZX plane
    height = 0.75     # along X in the ZX plane
    thickness = 0.03  # extrude along Y

    # Build the right triangle in the ZX plane (workplane "XZ"),
    # then extrude along the workplane normal (+Y).
    tri_prism = (
        cq.Workplane("XZ")
        .moveTo(0, 0)                 # (X=0, Z=0)
        .lineTo(height, 0)            # to (X=height, Z=0)
        .lineTo(0, base)              # to (X=0, Z=base)
        .close()
        .extrude(thickness)           # extrude along +Y
    )

    # Translate so the prism is centered along the Y-axis (i.e., centered about Y=0)
    final_result = tri_prism.translate((0, -thickness / 2.0, 0))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00675092/gpt_generated.stl")