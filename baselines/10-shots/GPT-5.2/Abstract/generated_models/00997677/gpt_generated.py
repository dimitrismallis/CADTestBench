
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    top_len = 120.0   # main rectangle length (X)
    top_wid = 60.0    # main rectangle width  (Y)
    top_thk = 6.0     # small extrusion thickness (Z)

    col_len = 20.0    # column footprint length along X
    col_wid = 30.0    # column footprint width along Y
    col_h   = 40.0    # column height (protrusion)

    # Offset from each end of the top to the column center
    # (keeps columns near the ends, symmetric about origin)
    end_margin = 10.0
    col_center_x = (top_len / 2.0) - end_margin - (col_len / 2.0)

    # --- Build inverted-table-like shape ---
    result = (
        cq.Workplane("XY")
        # 1) Sketch main rectangle and extrude a small amount
        .rect(top_len, top_wid)
        .extrude(top_thk)

        # 2) On the top face, sketch two smaller rectangles at each end and extrude upward
        .faces(">Z").workplane()
        .pushPoints([(-col_center_x, 0.0), (col_center_x, 0.0)])
        .rect(col_len, col_wid)
        .extrude(col_h)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997677/gpt_generated.stl")