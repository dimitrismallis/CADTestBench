
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Right triangle in XY plane, then extrude in +Z
    # Triangle vertices: (0,0), (60,0), (0,40)
    base = 60.0
    height = 40.0
    thickness = 10.0

    tri = (
        cq.Workplane("XY")
        .polyline([(0, 0), (base, 0), (0, height)])
        .close()
        .extrude(thickness)
    )

    final_result = tri
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00006136/gpt_generated.stl")