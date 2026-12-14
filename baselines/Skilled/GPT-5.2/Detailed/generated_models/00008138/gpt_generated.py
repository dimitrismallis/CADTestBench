
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    h = 0.75
    od = 0.07812
    id_ = 0.046741

    ro = od / 2.0
    ri = id_ / 2.0

    # Build as an outer cylinder, then cut the inner cylinder through all
    tube = (
        cq.Workplane("XY")
        .circle(ro)
        .extrude(h, centered=False)          # from Z=0 to Z=+h
        .faces(">Z").workplane()
        .circle(ri)
        .cutThruAll()
        .translate((0, 0, h / 2.0))          # shift up by half height
    )

    final_result = tube
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00008138/gpt_generated.stl")