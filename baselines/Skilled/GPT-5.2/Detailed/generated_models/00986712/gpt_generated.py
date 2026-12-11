
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    L = 0.875
    W = 0.15
    H = 1.5

    fillet_r = 0.25

    hole_d = 0.3
    pad = -0.639071  # padding applied to length and height for hole placement

    # --- Base profile: rectangle with two filleted corners on the same long edge ---
    # Use a Sketch so we can fillet only the two vertices on one long edge.
    base_sk = (
        cq.Sketch()
        .rect(L, W)
        .vertices(">Y")          # pick the two corners on the +Y long edge
        .fillet(fillet_r)
    )

    body = cq.Workplane("XY").placeSketch(base_sk).extrude(H)

    # --- Holes: on the same side as the rounded corners (top face, near +Y edge) ---
    # "Evenly-spaced" along length: use the two ends of a construction rectangle.
    # Apply the requested padding to the length and height dimensions during hole creation.
    # Interpreting "height" here as the in-plane width direction for the top face layout.
    hole_rect_L = L + pad
    hole_rect_W = W + pad

    # Keep the construction rectangle valid even if padding makes it negative/small.
    hole_rect_L = max(1e-3, abs(hole_rect_L))
    hole_rect_W = max(1e-3, abs(hole_rect_W))

    final_result = (
        body
        .faces(">Z").workplane(centerOption="CenterOfMass")
        # construction rectangle defines two points (its vertices) for the two holes
        .rect(hole_rect_L, hole_rect_W, forConstruction=True)
        .vertices(">Y")          # choose the two vertices on the +Y side (same side as fillets)
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00986712/gpt_generated.stl")