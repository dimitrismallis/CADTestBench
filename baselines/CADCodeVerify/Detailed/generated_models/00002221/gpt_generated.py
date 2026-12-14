import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 0.0625   # along X
    width  = 0.75     # along Y
    height = 0.0034   # thickness (Z)

    # Floor rectangle: lying on XY plane, bottom face at Z=0, long edge along Y
    floor = (
        cq.Workplane("XY")
        .box(length, width, height, centered=(False, True, False))
        .translate((0, 0, 0))
    )

    # Wall rectangle: upright in YZ plane, long edge along Y, bottom face at Z=0, one face at X=length
    wall = (
        cq.Workplane("YZ")
        .box(height, width, length, centered=(False, True, False))
        .rotate((0,0,0), (0,1,0), -90)  # rotate to stand up from XY
        .translate((length, 0, 0))
    )

    # Combine both
    result = floor.union(wall)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00002221/gpt_generated.stl')