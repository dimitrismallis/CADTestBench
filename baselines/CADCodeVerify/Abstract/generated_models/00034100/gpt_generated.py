import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    rect_length = 60    # longer side (X)
    rect_width = 30     # shorter side (Y)
    rect_height = 10    # block thickness (Z)
    hole_diameter = 16  # diameter of the circular hole
    slit_width = 2      # width of the slit (thin)
    slit_clearance = 0.2  # small gap between circle and slit for realism

    # --- Create the rectangular block ---
    block = cq.Workplane("XY").box(rect_length, rect_width, rect_height, centered=True)

    # --- Create the circular hole ---
    # Place the circle above the midpoint (centered in X, offset in +Y)
    circle_center_x = 0
    circle_center_y = rect_width * 0.15  # 15% above center, adjust as needed
    block_with_hole = (
        block
        .faces(">Z")
        .workplane()
        .center(circle_center_x, circle_center_y)
        .hole(hole_diameter)
    )

    # --- Create the slit ---
    # The slit starts at the top of the circular hole and goes to the nearest short edge (+Y)
    circle_top_y = circle_center_y + hole_diameter / 2 + slit_clearance
    slit_end_y = rect_width / 2 + 0.1  # extend slightly past the edge for a clean cut

    slit_length = slit_end_y - circle_top_y
    slit_center_y = (circle_top_y + slit_end_y) / 2

    block_with_slit = (
        block_with_hole
        .faces(">Z")
        .workplane()
        .center(0, slit_center_y)
        .rect(slit_width, slit_length)
        .cutBlind(-rect_height - 1)  # cut through the block
    )

    return block_with_slit

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00034100/gpt_generated.stl')