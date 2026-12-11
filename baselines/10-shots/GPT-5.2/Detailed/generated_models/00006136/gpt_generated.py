
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    base_len = 1.04094
    height = 0.465517
    extrude_len = 0.75

    # Right triangle on the XY plane with vertices:
    # (0,0), (base_len,0), (0,height)
    tri = (
        cq.Workplane("XY")
        .polyline([(0, 0), (base_len, 0), (0, height)])
        .close()
    )

    final_result = tri.extrude(extrude_len)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00006136/gpt_generated.stl")