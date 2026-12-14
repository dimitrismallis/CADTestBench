
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    length = 0.75
    width = 0.5
    height = 0.375

    semi_diam = 0.5357
    semi_r = semi_diam / 2.0

    # --- Base solid: sketch rectangle on XY, then extrude up ---
    base = cq.Workplane("XY").rect(length, width).extrude(height)

    # --- Semi-circular cutout on one of the longer side faces (choose +Y face) ---
    # Create a workplane on the +Y face. On that face, the local 2D axes are:
    #   X -> global X (along the long direction)
    #   Y -> global Z (vertical)
    # We draw a semicircle whose flat edge lies on the face plane (y=0 in the face WP),
    # and whose bulge goes into the part (negative local Y), then cut through the width.
    cut = (
        base
        .faces(">Y").workplane(centerOption="CenterOfMass")
        # semicircle with diameter along the face plane (local Y=0), centered on the face
        .moveTo(-semi_r, 0)
        .threePointArc((0, semi_r), (semi_r, 0))
        .close()
        # cut into the solid: from +Y face toward -Y, through entire width
        .cutThruAll()
    )

    final_result = cut
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00995759/gpt_generated.stl")