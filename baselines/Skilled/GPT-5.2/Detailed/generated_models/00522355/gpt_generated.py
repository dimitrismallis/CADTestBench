
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    h = 0.75
    od = 0.533654
    wall = 0.017308
    r_outer = od / 2.0
    r_inner = r_outer - wall

    # Bottom center hollow feature
    tiny_d = 0.090144
    tiny_r = tiny_d / 2.0
    tiny_depth = 0.034616

    # --- Model ---
    # Create hollow cylinder (tube) extruded along +Z from the XY plane
    tube = (
        cq.Workplane("XY")
        .circle(r_outer)
        .circle(r_inner)
        .extrude(h)
    )

    # Close off the bottom with a disk (cap) at Z=0
    # (Additive solid disk; then we will cut the tiny hollow feature into it)
    capped = tube.union(
        cq.Workplane("XY").circle(r_outer).extrude(wall)
    )

    # Create tiny hollow circle (a cylindrical pocket) in the middle of the bottom cap
    final_result = (
        capped
        .faces("<Z").workplane(centerOption="CenterOfMass")
        .circle(tiny_r)
        .cutBlind(tiny_depth)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00522355/gpt_generated.stl")