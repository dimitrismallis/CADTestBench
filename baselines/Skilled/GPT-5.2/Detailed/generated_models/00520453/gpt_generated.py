
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm / generic units) ---
    base_len = 0.95149
    tri_h    = 0.15482
    extrude_h = 0.11183

    # Isosceles triangle in XY:
    # Base centered on X axis at y=0, apex at y=+height
    p1 = (-base_len / 2.0, 0.0)
    p2 = ( base_len / 2.0, 0.0)
    p3 = (0.0, tri_h)

    final_result = (
        cq.Workplane("XY")
        .polyline([p1, p2, p3])
        .close()
        .extrude(extrude_h)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00520453/gpt_generated.stl")