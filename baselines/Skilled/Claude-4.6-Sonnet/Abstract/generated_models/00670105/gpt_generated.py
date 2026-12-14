
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    width = 40.0        # width of the rectangular base
    rect_height = 30.0  # height of the rectangular lower part
    apex_height = 20.0  # height of the triangular upper part (apex above rectangle)
    extrude_depth = 50.0  # depth of the prism extrusion

    # --- Define pentagon vertices ---
    # The pentagon has a rectangular lower portion and a triangular upper portion.
    # Bottom-left, bottom-right, top-right, apex, top-left (going counter-clockwise or clockwise)
    half_w = width / 2.0

    # Vertices of the "house" pentagon:
    # Bottom-left:  (-half_w, 0)
    # Bottom-right: ( half_w, 0)
    # Top-right:    ( half_w, rect_height)
    # Apex:         (0,       rect_height + apex_height)
    # Top-left:     (-half_w, rect_height)

    final_result = (
        cq.Workplane("XY")
        .moveTo(-half_w, 0)
        .lineTo( half_w, 0)
        .lineTo( half_w, rect_height)
        .lineTo(0,       rect_height + apex_height)
        .lineTo(-half_w, rect_height)
        .close()
        .extrude(extrude_depth)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670105/gpt_generated.stl")