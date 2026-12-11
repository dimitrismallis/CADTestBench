
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base rectangle (in XY), then extrude +Z
    L = 0.875
    W = 0.15
    H = 1.5

    fillet_r = 0.25

    hole_d = 0.3
    pad = -0.639071  # padding applied to length and height dimensions for hole placement logic

    # Create the 2D profile with two filleted corners on the same long edge (the +Y edge)
    profile = (
        cq.Workplane("XY")
        .rect(L, W)
        .vertices(">Y")          # picks the two corners on the +Y edge (same long edge)
        .fillet(fillet_r)
    )

    body = profile.extrude(H)

    # Hole placement:
    # "same side as the rounded corners" -> use the +Y face (corresponds to the +Y edge in the sketch).
    # Evenly spaced and close to each rounded corner along X.
    #
    # The prompt also requests adjusting placement by adding padding to length and height during hole creation.
    # We'll use an "effective" length and height (L+pad, H+pad) to determine offsets.
    L_eff = L + pad
    H_eff = H + pad

    # Use magnitudes to avoid sign issues due to negative pad; placement is "close to corners"
    x_inset = max(0.02, abs(L_eff) / 2.0)   # derived from padded length
    z_inset = max(0.02, abs(H_eff) / 2.0)   # derived from padded height

    # Clamp to ensure points remain on the face (within half-length/height)
    x_inset = min(x_inset, L / 2.0 - 1e-3)
    z_inset = min(z_inset, H / 2.0 - 1e-3)

    holes = (
        body
        .faces(">Y").workplane(centerOption="CenterOfMass")
        .pushPoints([(-x_inset, z_inset), (x_inset, z_inset)])
        .hole(hole_d)
    )

    final_result = holes
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00986712/gpt_generated.stl")