
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Square 0.25 x 0.25 on XY, extruded +Z by 0.5
    final_result = (
        cq.Workplane("XY")
        .rect(0.25, 0.25)
        .extrude(0.5)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00520974/gpt_generated.stl")