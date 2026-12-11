
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (interpreting "units" as mm, per CadQuery default)
    L = 0.0625   # length (along the long edge to be joined)
    W = 0.75     # width (extends away from the joint)
    H = 0.0034   # thickness/height

    # Make a "floor" plate: long edge along X, width along Y, thickness along +Z
    floor = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))

    # Make a "wall" plate by rotating an identical plate so it stands vertical,
    # then translate it so it shares the same long edge with the floor.
    # After rotation about X by +90°:
    #   - original Y becomes Z (height of wall away from joint)
    #   - original Z becomes -Y (thickness)
    wall = (
        cq.Workplane("XY")
        .box(L, W, H, centered=(True, True, False))
        .rotate((0, 0, 0), (1, 0, 0), 90)
        # Align the shared long edge at y=0, z=0:
        # floor spans y in [0, W], z in [0, H]
        # rotated wall spans y in [-H, 0], z in [0, W]
        .translate((0, H, 0))
    )

    final_result = floor.union(wall)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00002221/gpt_generated.stl")