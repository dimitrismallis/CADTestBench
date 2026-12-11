
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    rect_len = 0.75
    rect_wid = 0.75
    semi_d = 0.75
    semi_r = semi_d / 2.0

    height = 0.16071

    hole_d = 0.267857
    hole_r = hole_d / 2.0

    # Build a "tag" profile: rectangle with a semicircle attached at the bottom.
    # Place rectangle centered on X, with its bottom edge at y=0.
    # Place semicircle centered at (0,0) and keep only the lower half (y <= 0).
    tag_profile = (
        cq.Workplane("XY")
        # rectangle: centered in X, spans y=[0, rect_wid]
        .center(0, rect_wid / 2.0)
        .rect(rect_len, rect_wid)
        .center(0, -rect_wid / 2.0)
        # add full circle then clip to lower half to make a semicircle
        .circle(semi_r)
        .intersect(cq.Workplane("XY").rect(10 * semi_d, 10 * semi_d, centered=True).translate((0, -5 * semi_d, 0)))
        # combine rectangle + semicircle into one face
        .union()
    )

    # Extrude to thickness
    body = tag_profile.extrude(height)

    # Cut hole at center of semicircle (0,0), through the full thickness
    final_result = (
        body
        .faces(">Z").workplane(centerOption="ProjectedOrigin")
        .circle(hole_r)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00031303/gpt_generated.stl")