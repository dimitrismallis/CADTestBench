
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Units: meters
    # Plan-view (XY) dimensions
    col_len = 0.05           # column "depth" in X
    col_wid = 0.35           # column width in Y (slightly larger than the horizontal section)
    beam_len = 1.175         # horizontal section length in X
    beam_wid = 0.35          # horizontal section width in Y

    # Heights (Z)
    col_h = 0.725            # column height
    beam_h = 0.025           # horizontal section height

    # Make the columns "slightly larger width" than the horizontal section
    # If equal was provided, increase column width by a small amount.
    eps = 0.005
    col_wid_eff = col_wid + eps
    beam_wid_eff = beam_wid

    # Column positions along X: one at each end of the beam
    left_col_cx = -beam_len / 2 + col_len / 2
    right_col_cx = beam_len / 2 - col_len / 2

    # Build as union of 3 boxes:
    # - Two tall columns
    # - One thin "tabletop" connecting them at the top
    left_col = (
        cq.Workplane("XY")
        .center(left_col_cx, 0)
        .box(col_len, col_wid_eff, col_h, centered=True)
    )

    right_col = (
        cq.Workplane("XY")
        .center(right_col_cx, 0)
        .box(col_len, col_wid_eff, col_h, centered=True)
    )

    # Top horizontal section: place it so its top is flush with the tops of the columns
    top_z = col_h / 2 - beam_h / 2
    top_beam = (
        cq.Workplane("XY")
        .center(0, 0)
        .box(beam_len, beam_wid_eff, beam_h, centered=True)
        .translate((0, 0, top_z))
    )

    final_result = left_col.union(right_col).union(top_beam)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00985066/gpt_generated.stl")