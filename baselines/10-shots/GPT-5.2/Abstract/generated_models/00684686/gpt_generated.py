
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    plate_w = 100.0
    plate_h = 60.0
    plate_t = 5.0  # "slightly extrude"

    # Inner rectangular hole ~1/4 area of outer rectangle:
    # (w/2)*(h/2) = 1/4 of (w*h)
    hole_w = plate_w * 0.5
    hole_h = plate_h * 0.5

    # Place hole near the bottom with a small gap
    bottom_gap = 5.0
    # Outer rectangle spans Y from -plate_h/2 to +plate_h/2
    # Put hole center at: bottom edge + gap + half hole height
    hole_center_y = (-plate_h / 2.0) + bottom_gap + (hole_h / 2.0)

    # --- Build plate ---
    plate = (
        cq.Workplane("XY")
        .rect(plate_w, plate_h)
        .extrude(plate_t)
    )

    # --- Cut rectangular hole (negative extrude from top face) ---
    result = (
        plate
        .faces(">Z").workplane()
        .center(0, hole_center_y)
        .rect(hole_w, hole_h)
        .cutBlind(-plate_t)  # cut down through the plate thickness
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00684686/gpt_generated.stl")