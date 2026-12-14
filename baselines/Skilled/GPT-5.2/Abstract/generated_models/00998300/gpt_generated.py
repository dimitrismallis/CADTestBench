
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    stem_h = 80.0          # long vertical rectangle height
    stem_w = 16.0          # width (also the thickness of the T bar in Y)
    bar_len = stem_h * 0.25  # horizontal rectangle length ~ 1/4 of stem height
    extrude_thk = 6.0      # small extrusion amount (Z)
    bar_attach_z = stem_h * 0.70  # connect closer to the top
    skew_x = 10.0          # skew amount (top shifted in +X)

    # --- Build: skewed vertical stem (parallelogram in XY, extruded in Z) ---
    # Bottom edge centered at origin; top edge shifted by skew_x.
    stem_profile = (
        cq.Workplane("XY")
        .polyline([
            (-stem_w / 2, 0.0),
            ( stem_w / 2, 0.0),
            ( stem_w / 2 + skew_x, stem_h),
            (-stem_w / 2 + skew_x, stem_h),
        ])
        .close()
    )

    stem = stem_profile.extrude(extrude_thk)

    # --- Build: horizontal bar (same width as stem_w in Y), attached near top ---
    # Place bar so its left end meets the stem centerline at the attachment height,
    # and skew it slightly by shifting its top edge in +X.
    bar_h = stem_w  # "same width as the original rectangle" (interpreted as same Y thickness)
    bar_skew = skew_x * 0.35

    bar_profile = (
        cq.Workplane("XY")
        .center(0.0, bar_attach_z)
        .polyline([
            (0.0, -bar_h / 2),
            (bar_len, -bar_h / 2),
            (bar_len + bar_skew,  bar_h / 2),
            (0.0 + bar_skew,      bar_h / 2),
        ])
        .close()
    )

    bar = bar_profile.extrude(extrude_thk)

    final_result = stem.union(bar)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00998300/gpt_generated.stl")