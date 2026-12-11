
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    side = 0.86802
    r = side / 2.0
    height = 0.152284

    # Build a "tombstone" profile: square + semicircle on top
    # Square spans x=[-r, r], y=[-r, r]
    # Semicircle has center at (0, r) with radius r, spanning from (r, r) to (-r, r) over the top.
    profile = (
        cq.Workplane("XY")
        .moveTo(-r, -r)
        .lineTo(r, -r)
        .lineTo(r, r)
        .threePointArc((0, r + r), (-r, r))  # arc from (r,r) to (-r,r) via top point (0, 2r)
        .close()
    )

    final_result = profile.extrude(height)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00984488/gpt_generated.stl")