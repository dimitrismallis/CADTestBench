
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    main_len = 80.0   # X size of main rectangle (longer edge)
    main_wid = 40.0   # Y size of main rectangle

    tab_len = 18.0    # X size of side tabs (how far they stick out)
    tab_wid = 16.0    # Y size of side tabs (height along the long edge)

    thickness = 10.0  # extrusion height in +Z

    hole_d = 30.0     # diameter of central hole

    # --- 2D profile: main rectangle + two side rectangles centered on long edges ---
    profile = (
        cq.Workplane("XY")
        .rect(main_len, main_wid)
        # right tab (attached to center of +X long edge)
        .center(main_len / 2 + tab_len / 2, 0)
        .rect(tab_len, tab_wid)
        .center(-(main_len / 2 + tab_len / 2), 0)  # back to origin
        # left tab (attached to center of -X long edge)
        .center(-(main_len / 2 + tab_len / 2), 0)
        .rect(tab_len, tab_wid)
        .center((main_len / 2 + tab_len / 2), 0)   # back to origin
    )

    # --- Extrude and cut central hole ---
    final_result = (
        profile
        .extrude(thickness)
        .faces(">Z").workplane()
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997071/gpt_generated.stl")