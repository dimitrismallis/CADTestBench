
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters from prompt ---
    pts = [(0.6147, 0.0), (1.500795, 0.0), (0.886095, 0.354438), (0.0, 0.354438)]
    height = 0.425326

    hole_w = 0.306589
    hole_h = 0.25874

    # --- Base solid: parallelogram extruded ---
    base = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(height)
    )

    # Compute centroid of the 2D parallelogram to center the hole
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)

    # --- Cut: centered rectangular through-hole ---
    final_result = (
        base
        .faces(">Z")
        .workplane(centerOption="ProjectedOrigin")
        .center(cx, cy)
        .rect(hole_w, hole_h)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00039365/gpt_generated.stl")