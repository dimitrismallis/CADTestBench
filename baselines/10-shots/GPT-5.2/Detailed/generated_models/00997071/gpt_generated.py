
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    main_len = 0.636792   # X direction
    main_wid = 0.56638    # Y direction

    tab_len = main_len + 0.113207 * 2  # extends beyond main rectangle in X
    tab_wid = 0.141509                 # Y thickness of tabs

    height = 0.099057

    hole_diam = 0.318396

    # Tab center offsets in Y: attached at the center of the longer edges of main rectangle
    tab_offset_y = (main_wid / 2.0) + (tab_wid / 2.0)

    # Build 2D profile: main rectangle + two symmetric tabs (top and bottom)
    profile = (
        cq.Workplane("XY")
        .rect(main_len, main_wid)
        .rect(tab_len, tab_wid, centered=True).translate((0,  tab_offset_y, 0))
        .rect(tab_len, tab_wid, centered=True).translate((0, -tab_offset_y, 0))
        .union()
    )

    # Extrude and cut center hole through all
    result = (
        profile
        .extrude(height)
        .faces(">Z").workplane()
        .hole(hole_diam)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997071/gpt_generated.stl")