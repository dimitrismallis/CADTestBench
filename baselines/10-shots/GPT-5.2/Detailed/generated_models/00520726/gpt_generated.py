
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    block_L = 0.5
    block_W = 0.5
    block_H = 0.633333

    cyl_D = 0.316667
    cyl_R = cyl_D / 2.0
    cyl_H = 0.116667

    cav_L = 0.411666
    cav_W = 0.411666
    cav_depth = 0.533333
    cav_bottom_recess = 0.05  # cavity bottom is 0.05 above the block's bottom

    # Main block, centered by default about origin
    result = cq.Workplane("XY").box(block_L, block_W, block_H, centered=True)

    # Cylinder on top face, centered
    result = (
        result
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(cyl_R)
        .extrude(cyl_H)
    )

    # Bottom cavity:
    # Start from bottom face, offset inward by recess, then cut downward by cavity depth.
    # This leaves the cavity bottom recessed from the outer bottom surface.
    result = (
        result
        .faces("<Z").workplane(centerOption="CenterOfMass", offset=cav_bottom_recess)
        .rect(cav_L, cav_W)
        .cutBlind(-cav_depth)
    )

    # Translate so that the base of the rectangle (bottom of the main block) sits on Z=0
    result = result.translate((0, 0, block_H / 2.0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00520726/gpt_generated.stl")