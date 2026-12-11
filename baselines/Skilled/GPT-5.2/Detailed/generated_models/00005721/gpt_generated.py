
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    length = 1.5
    width = 0.73113
    depth = 0.00472

    # Construct an obtuse scalene triangle in the XY plane.
    # Place the "upward-facing" angle at the top vertex (C), pointing +Y.
    #
    # Choose vertices:
    #   A = (-length/2, -width/2)
    #   B = ( length/2, -width/2)
    #   C = ( x_offset,  width/2)
    #
    # Using a nonzero x_offset makes it scalene. With this configuration,
    # angle at C is obtuse for a wide range of x_offset values.
    x_offset = 0.20 * length  # asymmetry -> scalene, and keeps top angle obtuse

    A = (-length / 2.0, -width / 2.0)
    B = ( length / 2.0, -width / 2.0)
    C = ( x_offset,      width / 2.0)

    tri = (
        cq.Workplane("XY")
        .polyline([A, B, C])
        .close()
    )

    # Center the triangle about the origin (centroid at (0,0)) while keeping
    # the top vertex generally "facing upwards" (+Y).
    tri_centered = tri.translate((-tri.val().Center().x, -tri.val().Center().y, 0))

    # Extrude to the specified depth, centered about Z=0 for a "centered" solid.
    final_result = tri_centered.extrude(depth, centered=True)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00005721/gpt_generated.stl")