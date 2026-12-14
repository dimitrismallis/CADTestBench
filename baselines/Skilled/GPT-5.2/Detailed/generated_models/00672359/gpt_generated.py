
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    side = 0.32592
    tri_leg = side
    thickness = 0.023387

    # Build a 2D profile: a square plus a right triangle attached on the top edge.
    # Square is centered at origin; its top edge is at y = +side/2.
    # Triangle is right-angled with legs = side. One leg lies along the square's top edge.
    # We attach the triangle so its base runs from (-side/2, +side/2) to (+side/2, +side/2),
    # and the other leg goes upward to the apex at (-side/2, +side/2 + side).
    square = cq.Sketch().rect(side, side)

    triangle = (
        cq.Sketch()
        .polygon(
            [
                (-side / 2.0,  side / 2.0),          # left end of square's top edge
                ( side / 2.0,  side / 2.0),          # right end of square's top edge (leg along top edge)
                (-side / 2.0,  side / 2.0 + tri_leg) # apex (other leg vertical from left end)
            ]
        )
    )

    profile = square.face(triangle, mode="a")

    # Extrude to create the 3D object
    final_result = cq.Workplane("XY").placeSketch(profile).extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00672359/gpt_generated.stl")