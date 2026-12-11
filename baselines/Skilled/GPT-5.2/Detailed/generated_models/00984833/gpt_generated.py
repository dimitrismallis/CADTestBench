
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    length = 0.475652
    width_bottom = 0.049547
    width_top = 0.198188
    height = 0.317101

    # Bottom tier: rectangle extruded up from Z=0
    bottom = (
        cq.Workplane("XY")
        .rect(length, width_bottom)
        .extrude(height)
    )

    # Top tier: same length, different width, placed on top of the first tier
    top = (
        cq.Workplane("XY")
        .workplane(offset=height)
        .rect(length, width_top)
        .extrude(height)
    )

    final_result = bottom.union(top)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00984833/gpt_generated.stl")