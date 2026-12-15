
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base dimensions
    length = 0.337772   # X
    width  = 0.75       # Y
    height = 0.021792   # Z (initial base thickness)

    # Cutout margin (left/right and "top" in Y)
    margin = 0.01816

    # Cutout rectangle size (leave margin on both X sides and on +Y side;
    # cutout opens toward -Y to form a U)
    cut_len = length - 2.0 * margin
    cut_wid = width - margin  # leaves margin at +Y only

    # Build base, then cut the inner pocket to create a U-shaped solid
    result = (
        cq.Workplane("XY")
        .box(length, width, height)
        .faces(">Z").workplane()
        # Position the cutout so it is centered in X, has a margin at +Y,
        # and opens to -Y (U opening)
        .center(0, -margin / 2.0)
        .rect(cut_len, cut_wid)
        .cutThruAll()
    )

    # Extrude the U profile by a small amount to make it 3D (increase thickness)
    extra_extrude = 0.005
    result = result.faces(">Z").workplane().split(keepTop=True).extrude(extra_extrude)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00672098/gpt_generated.stl")