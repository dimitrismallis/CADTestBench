
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    main_len = 80.0   # X length of main rectangle (longer edge)
    main_wid = 40.0   # Y width of main rectangle
    tab_len  = 20.0   # X length of each side rectangle (tab)
    tab_wid  = 18.0   # Y width of each side rectangle
    thickness = 10.0  # Extrusion height in +Z

    hole_diam = 30.0  # Large circular hole diameter

    # --- Build 2D "puzzle piece" outline on XY ---
    # Main rectangle centered at origin
    main = cq.Workplane("XY").rect(main_len, main_wid)

    # Two smaller rectangles attached to the centers of the left/right long edges (at x = +/- main_len/2)
    # Each tab is centered vertically (y=0) and extends outward.
    left_tab = (
        cq.Workplane("XY")
        .center(-(main_len / 2 + tab_len / 2), 0)
        .rect(tab_len, tab_wid)
    )
    right_tab = (
        cq.Workplane("XY")
        .center((main_len / 2 + tab_len / 2), 0)
        .rect(tab_len, tab_wid)
    )

    # Combine into one wire, extrude, then cut the center hole
    result = (
        main
        .union(left_tab)
        .union(right_tab)
        .extrude(thickness)
        .faces(">Z").workplane()
        .hole(hole_diam)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997071/gpt_generated.stl")