
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    d1 = 0.38527
    h1 = 0.256849

    d2 = 0.256849
    h2 = 0.493151

    r1 = d1 / 2.0
    r2 = d2 / 2.0

    # First cylinder sits on the XY plane (base at Z=0, top at Z=h1)
    cyl1 = cq.Workplane("XY").circle(r1).extrude(h1)

    # Second cylinder connected to the center of the first cylinder's base (extends downward from Z=0)
    cyl2 = cq.Workplane("XY").circle(r2).extrude(-h2)

    final_result = cyl1.union(cyl2)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00005161/gpt_generated.stl")