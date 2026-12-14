
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Square 1.5 x 1.5, extruded to height 0.75
    final_result = (
        cq.Workplane("XY")
        .rect(1.5, 1.5)
        .extrude(0.75)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00008597/gpt_generated.stl")