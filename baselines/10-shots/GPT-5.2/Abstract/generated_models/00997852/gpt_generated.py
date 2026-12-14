
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base (larger) rectangle dimensions
    base_len = 80.0
    base_wid = 50.0
    base_h = 12.0

    # Top (smaller) rectangle dimensions (centered on the base)
    top_len = 60.0
    top_wid = 35.0
    top_h = 10.0

    # Create the tiered rectangular object
    result = (
        cq.Workplane("XY")
        # 1) Sketch and extrude the base rectangle
        .rect(base_len, base_wid)
        .extrude(base_h)
        # 2) Sketch a smaller centered rectangle on the top face and extrude upward
        .faces(">Z").workplane()
        .rect(top_len, top_wid)
        .extrude(top_h)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997852/gpt_generated.stl")