
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    base = 0.20312
    height = 0.20312
    extrude_h = 0.75

    # Right triangle in XY plane with right angle at origin:
    # (0,0) -> (base,0) -> (0,height)
    tri = (
        cq.Workplane("XY")
        .polyline([(0, 0), (base, 0), (0, height)])
        .close()
    )

    solid = tri.extrude(extrude_h)

    # Rotate -90 degrees about Y axis (through origin)
    final_result = solid.rotate((0, 0, 0), (0, 1, 0), -90)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00001977/gpt_generated.stl")