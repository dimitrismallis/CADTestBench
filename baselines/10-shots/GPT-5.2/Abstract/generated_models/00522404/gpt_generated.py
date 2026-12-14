
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    square_size = 40.0          # side length of the base square (in X and Z)
    base_thickness_y = 6.0      # small extrusion along Y for the base
    pillar_width = square_size * 0.5  # about half the square width (in Z)
    pillar_height_y = 200.0     # very large extrusion along Y for the pillar

    # Work on the XZ plane so extrusion goes along +Y
    wp = cq.Workplane("XZ")

    # Base: square on XZ, extruded a small amount along Y
    base = (
        wp
        .rect(square_size, square_size)   # (X, Z)
        .extrude(base_thickness_y)        # along +Y
    )

    # Pillar: smaller rectangle centered at same location, same length as square (X),
    # about half its width (Z), extruded a large amount along Y
    pillar = (
        wp
        .rect(square_size, pillar_width)  # (X, Z)
        .extrude(pillar_height_y)         # along +Y
    )

    final_result = base.union(pillar)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00522404/gpt_generated.stl")