
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    base_len = 1.49593
    top_len  = 0.910569
    trap_h   = 0.382114
    x_shift  = 0.026423
    width    = 0.589754  # extrusion distance

    # Trapezoid centered about its own centroidal axes in Y, with height along +Y.
    # Then shift slightly along +X as requested.
    #
    # Coordinates (in XY sketch plane):
    # bottom edge at y = -trap_h/2, top edge at y = +trap_h/2
    # centered in X, so half-lengths are used.
    b2 = base_len / 2.0
    t2 = top_len / 2.0
    yb = -trap_h / 2.0
    yt =  trap_h / 2.0

    trapezoid = (
        cq.Workplane("XY")
        .moveTo(-b2, yb)
        .lineTo( b2, yb)
        .lineTo( t2, yt)
        .lineTo(-t2, yt)
        .close()
        .translate((x_shift, 0, 0))
    )

    # Extrude to form a prism; keep it centered in Z by extruding symmetrically
    final_result = trapezoid.extrude(width, both=True)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00675952/gpt_generated.stl")