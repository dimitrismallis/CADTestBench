
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    base = 0.150756
    tri_height = 1.5
    extrude_h = 0.188445

    # Isosceles triangle:
    # Place base on X axis, centered at origin; apex on +Y axis.
    # Points: (-base/2, 0), (base/2, 0), (0, tri_height)
    p1 = (-base / 2.0, 0.0)
    p2 = ( base / 2.0, 0.0)
    p3 = (0.0, tri_height)

    tri = (
        cq.Workplane("XY")
        .moveTo(*p1)
        .lineTo(*p2)
        .lineTo(*p3)
        .close()
    )

    final_result = tri.extrude(extrude_h)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00670466/gpt_generated.stl")