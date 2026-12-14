
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    L = 1.5
    W = 0.52105
    H = 0.15789

    # Semi-circle diameter per description: (half the length) + 2*0.067116
    semi_d = (L / 2.0) + 2.0 * 0.067116
    semi_r = semi_d / 2.0

    # --- Base solid: long rectangular prism ---
    base = cq.Workplane("XY").box(L, W, H, centered=True)

    # --- Cut: semi-circle through the height, centered on one long side face ---
    # Choose one of the long side faces: the face at +Y (size L x H).
    # Create a workplane on that face, sketch a semicircle (flat edge on the face),
    # and cut through the full thickness (through W) of the prism.
    cut = (
        base
        .faces(">Y").workplane(centerOption="CenterOfMass")
        # On the +Y face workplane: X is along length, Y is along height.
        # Build a semicircle with its diameter along the face (horizontal chord),
        # bulging inward (toward -Y of this workplane, i.e., into the solid).
        .moveTo(-semi_r, 0)
        .radiusArc((semi_r, 0), semi_r)  # arc above/below depends on orientation; chord is the diameter
        .close()
        .cutThruAll()
    )

    final_result = cut
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00006892/gpt_generated.stl")