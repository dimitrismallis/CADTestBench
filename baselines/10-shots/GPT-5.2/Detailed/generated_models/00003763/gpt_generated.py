
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    h1, d1 = 0.248985, 0.192096
    h2, d2 = 0.220645, 0.13302
    h3, d3 = 0.070261, 0.250707
    total_h = 0.539891  # total length for the through cut
    cut_d = 0.098666

    r1, r2, r3 = d1 / 2.0, d2 / 2.0, d3 / 2.0
    cut_r = cut_d / 2.0

    # Build as a stacked coaxial assembly along +Z
    cyl1 = cq.Workplane("XY").circle(r1).extrude(h1)
    cyl2 = cq.Workplane("XY").workplane(offset=h1).circle(r2).extrude(h2)
    cyl3 = cq.Workplane("XY").workplane(offset=h1 + h2).circle(r3).extrude(h3)

    assembly = cyl1.union(cyl2).union(cyl3)

    # Through-hole (cut-out) centered on axis, spanning the full stacked height
    assembly = assembly.cut(
        cq.Workplane("XY").circle(cut_r).extrude(total_h)
    )

    final_result = assembly
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00003763/gpt_generated.stl")