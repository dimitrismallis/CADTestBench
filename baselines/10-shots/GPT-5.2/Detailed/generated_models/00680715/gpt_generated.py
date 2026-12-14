
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    height = 0.00656
    od = 1.5
    wall = 0.203459
    id_diam = od - 2.0 * wall  # central hole diameter

    ring = (
        cq.Workplane("XY")
        .circle(od / 2.0)
        .circle(id_diam / 2.0)
        .extrude(height, centered=True)  # center at Z=0 so mid-height aligns with center
    )

    # "Extrude along the x-axis": rotate the Z-extruded ring so its axis is along X
    ring_x = ring.rotate((0, 0, 0), (0, 1, 0), 90)

    # Ensure the ring's center is aligned to the midpoint of its height (already true due to centered=True)
    # and keep it located at the origin.
    final_result = ring_x.translate((0, 0, 0))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00680715/gpt_generated.stl")