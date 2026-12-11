
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Right-triangle dimensions (mm)
    base = 60.0
    height = 40.0
    thickness = 5.0  # marginal extrusion

    # Sketch a right triangle on the XY plane and extrude in +Z
    tri = (
        cq.Workplane("XY")
        .polyline([(0, 0), (base, 0), (0, height)])
        .close()
        .extrude(thickness)
    )

    final_result = tri
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00675092/gpt_generated.stl")