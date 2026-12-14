
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    h1 = 0.75
    d1 = 0.470339

    h2 = 0.082627
    d2 = 0.152542

    h3 = 0.190678
    d3 = 0.075981

    padding = 0.247881  # from edge of first cylinder

    r1 = d1 / 2.0
    r2 = d2 / 2.0
    r3 = d3 / 2.0

    # Place the large cylinder centered on origin; its circular bases are at Z=±h1/2
    base = cq.Workplane("XY").cylinder(h1, r1)

    # Position for the smaller cylinders on one circular base of the large cylinder:
    # - "slightly below the center" interpreted as offset in -Y direction
    # - padding measured from the outer edge of the large cylinder to the centerline of the small cylinders
    offset_from_center = max(0.0, r1 - padding)
    x0 = 0.0
    y0 = -offset_from_center

    # Build cylinders on the top face (>Z) so they protrude outward (+Z)
    top_wp = base.faces(">Z").workplane()

    cyl2 = top_wp.center(x0, y0).cylinder(h2, r2, centered=(True, True, False))
    cyl3 = top_wp.center(x0, y0).cylinder(h3, r3, centered=(True, True, False))

    result = base.union(cyl2).union(cyl3)

    # Rotate entire assembly by -90 degrees about Y-axis
    result = result.rotate((0, 0, 0), (0, 1, 0), -90)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00670268/gpt_generated.stl")