
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    L = 160.0   # plate length (X)
    W = 80.0    # plate width  (Y)
    T = 6.0     # plate thickness (Z)

    hole_d = 10.0
    edge_margin_x = 18.0  # distance from left edge to first hole center
    edge_margin_y = 14.0  # distance from top edge to hole center
    hole_pitch = 22.0     # spacing along length (X) between hole centers

    # --- Base plate ---
    plate = cq.Workplane("XY").rect(L, W).extrude(T)

    # --- Three small symmetric circular cutouts near top-left, along length ---
    # Plate is centered at origin, so:
    # left edge x = -L/2, top edge y = +W/2
    x0 = -L / 2 + edge_margin_x
    y0 =  W / 2 - edge_margin_y

    hole_pts = [(x0 + i * hole_pitch, y0) for i in range(3)]

    final_result = (
        plate
        .faces(">Z").workplane()
        .pushPoints(hole_pts)
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00984033/gpt_generated.stl")