
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    cyl_d = 0.988192
    cyl_h = 0.75

    oct_d = 0.79436  # interpreted as across-flats diameter (inscribed circle diameter)
    oct_r = oct_d / 2.0

    # Base cylinder
    result = (
        cq.Workplane("XY")
        .circle(cyl_d / 2.0)
        .extrude(cyl_h)
    )

    # Centered regular octagonal through-hole
    # Using polygon(8, 2*R) where R is circumradius; for an octagon, circumradius = inradius / cos(pi/8)
    circum_r = oct_r / math.cos(math.pi / 8.0)
    oct_across_vertices_d = 2.0 * circum_r

    result = (
        result
        .faces(">Z").workplane()
        .polygon(8, oct_across_vertices_d)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997536/gpt_generated.stl")