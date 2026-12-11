
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    page_width   = 80.0   # X dimension (landscape width)
    page_height  = 100.0  # Y dimension (portrait height)
    page_thick   = 2.0    # Z extrusion (thin, like a sheet of paper)

    hole_diameter = 6.0   # punch-hole diameter
    hole_x        = -page_width / 2 + 10.0   # near the left edge
    hole_y_offset = page_height / 2 - 12.0   # distance from top/bottom centre

    # --- Build the page body ---
    page = (
        cq.Workplane("XY")
        .rect(page_width, page_height)          # 2-D rectangle sketch
        .extrude(page_thick)                    # extrude to thin slab
    )

    # --- Add the two punch holes ---
    # Work on the top face, then drill through the full thickness
    page_with_holes = (
        page
        .faces(">Z")
        .workplane()
        # Push the two hole-centre points onto the stack
        .pushPoints([
            (hole_x,  hole_y_offset),   # top-left hole
            (hole_x, -hole_y_offset),   # bottom-left hole
        ])
        .hole(hole_diameter)            # cuts through the entire solid
    )

    return page_with_holes

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670454/gpt_generated.stl")