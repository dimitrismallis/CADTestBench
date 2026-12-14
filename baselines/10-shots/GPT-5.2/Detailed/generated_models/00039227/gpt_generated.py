
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as provided)
    cyl_d = 1.27949
    cyl_r = cyl_d / 2.0
    rect_len = 0.787604
    rect_wid = 0.506095

    # Choose a reasonable height since none was specified
    height = 1.0

    # Cylinder with a centered rectangular cutout (through all)
    final_result = (
        cq.Workplane("XY")
        .circle(cyl_r)
        .extrude(height)
        .faces(">Z").workplane()
        .rect(rect_len, rect_wid)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00039227/gpt_generated.stl")