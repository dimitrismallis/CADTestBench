
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Cylinder 1 (base)
    d1 = 40.0
    h1 = 30.0

    # Cylinder 2 (same height, smaller diameter), attached to center of cyl1 base
    d2 = 20.0
    h2 = h1

    # Cylinder 3 (shorter height, larger diameter), attached to center of cyl2 top
    d3 = 55.0
    h3 = 15.0

    # Through cut-out (coaxial through all three)
    d_hole = 6.0

    # --- Build stacked cylinders along +Z ---
    cyl1 = cq.Workplane("XY").circle(d1 / 2).extrude(h1)

    # Attach cyl2 to the center of cyl1 base (z=0), extending downward
    cyl2 = (
        cq.Workplane("XY")
        .workplane(offset=0)
        .circle(d2 / 2)
        .extrude(-h2)
    )

    # Attach cyl3 to the center of cyl2 other base (its bottom at z=-h2), extending further downward
    cyl3 = (
        cq.Workplane("XY")
        .workplane(offset=-h2)
        .circle(d3 / 2)
        .extrude(-h3)
    )

    solid = cyl1.union(cyl2).union(cyl3)

    # --- Coaxial cut-out through entire combined length ---
    total_min_z = -(h2 + h3)
    total_max_z = h1
    total_len = total_max_z - total_min_z

    cut = (
        cq.Workplane("XY")
        .workplane(offset=total_min_z)
        .circle(d_hole / 2)
        .extrude(total_len)
    )

    final_result = solid.cut(cut)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00003763/gpt_generated.stl")