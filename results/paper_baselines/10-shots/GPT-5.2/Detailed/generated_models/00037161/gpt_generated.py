
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    plate_len = 1.5
    plate_wid = 1.5
    plate_h = 0.0255

    cut_len = 0.12
    cut_wid = 0.24

    # Base plate with centered rectangular through-cut (same height as plate)
    final_result = (
        cq.Workplane("XY")
        .box(plate_len, plate_wid, plate_h)
        .faces(">Z").workplane()
        .rect(cut_len, cut_wid)
        .cutBlind(-plate_h)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00037161/gpt_generated.stl")