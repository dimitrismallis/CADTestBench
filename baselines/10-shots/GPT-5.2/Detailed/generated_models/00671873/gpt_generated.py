
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    base_len = 0.75
    base_wid = 0.658737
    base_h = 0.284211

    step_len = 0.347368
    step_h = 0.135789  # width matches base_wid

    total_h = base_h + step_h

    # Create a connected side profile (X-Z plane) then extrude along Y for the width
    # Profile is a "step" shape:
    # - Lower level: length = base_len, height = base_h
    # - Upper level (on top): length = step_len, height = base_h + step_h
    profile = (
        cq.Workplane("XZ")
        .moveTo(0, 0)
        .lineTo(base_len, 0)
        .lineTo(base_len, base_h)
        .lineTo(step_len, base_h)
        .lineTo(step_len, total_h)
        .lineTo(0, total_h)
        .close()
    )

    final_result = profile.extrude(base_wid)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00671873/gpt_generated.stl")