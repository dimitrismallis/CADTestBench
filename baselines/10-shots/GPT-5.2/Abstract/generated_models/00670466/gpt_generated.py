
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    base_len = 60.0          # length of the base (along X)
    height = 8.0             # small height -> base angles close to 90 degrees
    thickness = 20.0         # extrusion distance (+Z)

    # Isosceles triangle points (centered about X=0)
    # Base endpoints at y=0, apex at y=height
    p1 = (-base_len / 2.0, 0.0)
    p2 = ( base_len / 2.0, 0.0)
    p3 = (0.0, height)

    result = (
        cq.Workplane("XY")
        .polyline([p1, p2, p3])
        .close()
        .extrude(thickness)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00670466/gpt_generated.stl")