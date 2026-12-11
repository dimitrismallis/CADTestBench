
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    base = 0.75
    height = 0.75
    thickness = 0.03

    # Create the right triangle profile in the ZX plane:
    # Points: (Z,X) = (0,0) -> (base,0) -> (0,height)
    tri_prism = (
        cq.Workplane("ZX")
        .polyline([(0, 0), (base, 0), (0, height)])
        .close()
        .extrude(thickness)  # extrudes normal to ZX plane => along +Y
        .translate((0, -thickness / 2.0, 0))  # center along Y-axis
    )

    final_result = tri_prism
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00675092/gpt_generated.stl")