
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    base_len_x = 1.1056
    base_wid_y = 1.22951

    tab_len_x = 1.76342
    tab_wid_y = 0.368852
    tab_height_z = 2.0 * tab_wid_y  # not used in sketch; included per prompt

    extrude_z = 0.122951

    # Base rectangle centered at origin
    base = cq.Workplane("XY").rect(base_len_x, base_wid_y)

    # Two side rectangles ("tabs") centered on the horizontal centerline (y=0),
    # placed on left and right edges of the base rectangle.
    # Each tab is centered at x = +/- (base_len_x/2), so it straddles the base edge.
    left_tab = (
        cq.Workplane("XY")
        .center(-base_len_x / 2.0, 0)
        .rect(tab_len_x, tab_wid_y)
    )
    right_tab = (
        cq.Workplane("XY")
        .center(base_len_x / 2.0, 0)
        .rect(tab_len_x, tab_wid_y)
    )

    # Combine into one closed sketch and extrude
    final_result = (
        base
        .union(left_tab)
        .union(right_tab)
        .extrude(extrude_z)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997065/gpt_generated.stl")