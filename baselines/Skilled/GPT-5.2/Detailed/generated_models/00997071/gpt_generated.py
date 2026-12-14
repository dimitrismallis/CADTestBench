
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    main_len = 0.636792
    main_wid = 0.56638

    tab_len = main_len + 0.113207 * 2.0
    tab_wid = 0.141509

    height = 0.099057

    hole_d = 0.318396

    # --- Build 2D profile: main rectangle + two symmetric side rectangles ---
    # Main rectangle centered at origin
    base = cq.Workplane("XY").rect(main_len, main_wid)

    # Side rectangles centered on the midpoints of the longer edges (along X),
    # i.e., attached to +Y and -Y sides of the main rectangle.
    y_off = (main_wid / 2.0) + (tab_wid / 2.0)
    profile = (
        base
        .union(cq.Workplane("XY").center(0,  y_off).rect(tab_len, tab_wid))
        .union(cq.Workplane("XY").center(0, -y_off).rect(tab_len, tab_wid))
    )

    # --- Extrude and cut center hole ---
    final_result = (
        profile
        .extrude(height)
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997071/gpt_generated.stl")