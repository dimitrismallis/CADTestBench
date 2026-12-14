
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    height = 0.75
    outer_d = 0.533654
    wall_t = 0.017308
    outer_r = outer_d / 2.0
    inner_r = outer_r - wall_t

    # Bottom center feature
    tiny_d = 0.090144
    tiny_r = tiny_d / 2.0
    tiny_depth = 0.034616

    # Create hollow cylinder (tube) extruded along +Z from Z=0
    tube = (
        cq.Workplane("XY")
        .circle(outer_r)
        .circle(inner_r)
        .extrude(height)
    )

    # Close off the bottom by adding a disk (cap) at Z=0
    bottom_cap = (
        cq.Workplane("XY")
        .circle(outer_r)
        .extrude(wall_t)  # thin cap thickness
    )

    # Combine tube + bottom cap
    body = tube.union(bottom_cap)

    # Create a tiny hollow pocket in the middle of the bottom cap:
    # annular cut with the same wall thickness, cut down into the cap/body.
    tiny_inner_r = max(tiny_r - wall_t, tiny_r * 0.1)  # ensure positive inner radius
    body = (
        body.faces("<Z")
        .workplane()
        .circle(tiny_r)
        .circle(tiny_inner_r)
        .cutBlind(-tiny_depth)
    )

    final_result = body
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00522355/gpt_generated.stl")