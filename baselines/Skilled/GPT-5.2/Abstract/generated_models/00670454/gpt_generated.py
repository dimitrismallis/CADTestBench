
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    page_w = 80.0     # X size
    page_h = 120.0    # Y size
    page_t = 2.0      # Z thickness (small)

    hole_d = 6.0
    hole_margin_x = 10.0  # distance from left edge to hole center
    hole_margin_y = 15.0  # distance from top/bottom edge to hole center

    # --- Base "page" from a rectangle sketch, then extrude ---
    page = (
        cq.Workplane("XY")
        .rect(page_w, page_h)
        .extrude(page_t)
    )

    # Hole centers on the top face, near the left edge, at top and bottom
    x_hole = -page_w / 2 + hole_margin_x
    y_top =  page_h / 2 - hole_margin_y
    y_bot = -page_h / 2 + hole_margin_y

    final_result = (
        page
        .faces(">Z").workplane()
        .pushPoints([(x_hole, y_top), (x_hole, y_bot)])
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00670454/gpt_generated.stl")