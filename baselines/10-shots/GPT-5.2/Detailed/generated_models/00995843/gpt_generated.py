
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    d1 = 0.567213
    h1 = 0.5625

    d2 = 0.266022  # smaller top cylinder diameter
    h2 = 0.1875

    final_result = (
        cq.Workplane("XY")
        # Base cylinder
        .circle(d1 / 2.0)
        .extrude(h1)
        # Top smaller cylinder (same center)
        .faces(">Z").workplane()
        .circle(d2 / 2.0)
        .extrude(h2)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00995843/gpt_generated.stl")