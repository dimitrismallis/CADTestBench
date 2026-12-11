
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    base_side = 40.0          # square side length (in X and Z)
    base_thickness = 8.0      # small extrusion along Y
    pillar_width = base_side * 0.5  # half the square width (in Z)
    pillar_height = 200.0     # very large extrusion along Y

    # Build on the XZ plane so extrusion goes along +Y
    base = (
        cq.Workplane("XZ")
        .rect(base_side, base_side)     # width in X, height in Z
        .extrude(base_thickness)        # along +Y
    )

    # Pillar: same length as square in X, half width in Z, centered on same origin
    pillar = (
        base
        .faces(">Y").workplane(centerOption="CenterOfMass")
        .rect(base_side, pillar_width)
        .extrude(pillar_height, combine=True)
    )

    final_result = pillar
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00522404/gpt_generated.stl")