
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    L = 1.5
    W = 0.52105
    H = 0.15789

    # Semi-circle diameter as specified: (half the length) + 2*0.067116
    # Note: the value given in the prompt (~1.701232) does not match this formula.
    # We'll use the formula exactly as stated.
    semi_d = (L / 2.0) + 2.0 * 0.067116
    semi_r = semi_d / 2.0

    # Base prism centered on origin
    base = cq.Workplane("XY").box(L, W, H, centered=True)

    # Cut a semi-cylinder "through the height" (along Z), positioned on a long face.
    # We sketch on a long side face (Y = +W/2), and cut inward.
    # The semi-circle is placed so its diameter lies along the face (flat edge on the face),
    # centered in X and Z on that face.
    cut = (
        base.faces(">Y").workplane(centerOption="CenterOfBoundBox")
        # Make a semi-circle (flat edge at y=0 in the sketch plane, arc in +y)
        .moveTo(-semi_r, 0)
        .threePointArc((0, semi_r), (semi_r, 0))
        .close()
        # Cut through the full thickness (across the width of the prism)
        .cutThruAll()
    )

    final_result = cut
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00006892/gpt_generated.stl")