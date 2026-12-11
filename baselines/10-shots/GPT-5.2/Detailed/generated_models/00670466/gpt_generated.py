
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Target dimensions (units as provided)
    base = 0.150756
    tri_height = 1.5
    extrude_h = 0.188445

    # Isosceles triangle with a very short base and tall height.
    # Place base on the X-axis, centered at origin; apex above at +Y.
    p1 = (-base / 2.0, 0.0)
    p2 = ( base / 2.0, 0.0)
    p3 = (0.0, tri_height)

    final_result = (
        cq.Workplane("XY")
        .polyline([p1, p2, p3])
        .close()
        .extrude(extrude_h)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00670466/gpt_generated.stl")