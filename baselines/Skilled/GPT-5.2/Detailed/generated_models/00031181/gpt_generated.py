
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # CadQuery units are millimeters by default. Convert meters -> mm.
    length_mm = 0.61135 * 1000.0
    width_mm  = 0.36026 * 1000.0
    height_mm = 0.33843 * 1000.0

    final_result = (
        cq.Workplane("XY")
        .box(length_mm, width_mm, height_mm, centered=True)  # centered at origin
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00031181/gpt_generated.stl")