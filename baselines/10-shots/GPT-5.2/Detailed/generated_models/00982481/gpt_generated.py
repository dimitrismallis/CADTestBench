
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    cyl_d = 0.681818
    cyl_h = 0.681818

    top_d = 1.5
    top_h = 0.252273

    # Base cylinder (extruded from XY up in +Z)
    base = (
        cq.Workplane("XY")
        .circle(cyl_d / 2.0)
        .extrude(cyl_h)
    )

    # Larger circle placed on the top face of the base cylinder and extruded upward
    top_seg = (
        base
        .faces(">Z").workplane()
        .circle(top_d / 2.0)
        .extrude(top_h)
    )

    final_result = top_seg
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00982481/gpt_generated.stl")