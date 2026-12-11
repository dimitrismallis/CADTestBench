
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    base_len = 1.5
    base_wid = 0.75
    base_thk = 0.034954

    col_len = 0.35911
    col_wid = 0.581568
    col_h = 0.699153

    margin = 0.055864  # margin from the base rectangle edge along the length direction

    # Build base (centered on origin)
    base = cq.Workplane("XY").box(base_len, base_wid, base_thk, centered=True)

    # Compute symmetric column center positions along X (length direction)
    x_center_offset = (base_len / 2.0) - margin - (col_len / 2.0)

    # Create two columns on the top face of the base
    # Columns are centered in Y, and placed at +/- x_center_offset
    columns = (
        base.faces(">Z").workplane()
        .pushPoints([(x_center_offset, 0.0), (-x_center_offset, 0.0)])
        .rect(col_len, col_wid)
        .extrude(col_h)
    )

    # Translate so that the base of the columns (top of the base plate) aligns with Z=0
    # Since the plate is centered at Z=0, its top is at +base_thk/2.
    final_result = columns.translate((0.0, 0.0, -base_thk / 2.0))
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997677/gpt_generated.stl")