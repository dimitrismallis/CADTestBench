
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    top_len = 120.0   # length of main rectangle (X)
    top_wid = 50.0    # width of main rectangle (Y)
    top_thk = 6.0     # small extrusion thickness (+Z)

    col_len = 20.0    # column footprint length (X)
    col_wid = 30.0    # column footprint width (Y)
    col_h   = 40.0    # column height (+Z), protruding from the surface

    # Place columns symmetrically near each end along X
    end_margin = 10.0
    col_x = (top_len / 2.0) - end_margin - (col_len / 2.0)

    # --- Model ---
    # 1) Base "table top" rectangle extruded a small amount
    base = cq.Workplane("XY").rect(top_len, top_wid).extrude(top_thk)

    # 2) Two smaller rectangles on the top face, symmetric at each end, extruded as columns
    result = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints([(-col_x, 0.0), (col_x, 0.0)])
        .rect(col_len, col_wid)
        .extrude(col_h)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997677/gpt_generated.stl")