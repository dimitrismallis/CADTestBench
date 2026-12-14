
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (as given; CadQuery units are arbitrary but typically mm)
    outer_len = 0.1875   # X
    outer_wid = 0.1875   # Y
    height    = 0.75     # Z extrusion height

    pad = 0.014063       # wall thickness on each side (internal padding)

    inner_len = outer_len - 2 * pad
    inner_wid = outer_wid - 2 * pad
    if inner_len <= 0 or inner_wid <= 0:
        raise ValueError("Padding is too large; inner dimensions became non-positive.")

    # Build hollow rectangular pipe by extruding outer profile and cutting inner profile
    pipe = (
        cq.Workplane("XY")
        .rect(outer_len, outer_wid)
        .extrude(height)
        .faces(">Z").workplane()
        .rect(inner_len, inner_wid)
        .cutThruAll()
    )

    # Rotate 90 degrees about X-axis (around global origin)
    final_result = pipe.rotate((0, 0, 0), (1, 0, 0), 90)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00670256/gpt_generated.stl")