
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    d1 = 0.38527
    h1 = 0.256849

    d2 = 0.256849
    h2 = 0.493151

    r1 = d1 / 2.0
    r2 = d2 / 2.0

    # --- Model ---
    # First cylinder sits on the XY plane with its base at Z=0
    cyl1 = cq.Workplane("XY").circle(r1).extrude(h1)

    # Second cylinder is connected to the center of the first cylinder's base (Z=0),
    # extending downward so it shares the same base center point.
    cyl2 = cq.Workplane("XY").circle(r2).extrude(-h2)

    final_result = cyl1.union(cyl2)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00005161/gpt_generated.stl")