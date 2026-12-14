
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Tabletop (the flat rectangular surface)
    top_length = 120.0
    top_width  = 60.0
    top_height = 8.0   # small extrusion for the tabletop

    # Legs (rectangular columns protruding downward from the tabletop)
    leg_length = 20.0
    leg_width  = 20.0
    leg_height = 50.0  # how far the legs protrude

    # Margin from the ends of the tabletop to center the legs
    leg_margin_x = 15.0   # offset from each end along the length axis

    # --- Build the tabletop ---
    result = (
        cq.Workplane("XY")
        .rect(top_length, top_width)
        .extrude(top_height)
    )

    # --- Add legs on the top face (inverted table: legs point upward) ---
    # The tabletop top face is at Z = top_height.
    # We place two legs symmetrically along the X axis,
    # one near each end of the rectangle.

    leg_x_offset = top_length / 2.0 - leg_margin_x  # distance from center to leg center

    result = (
        result
        .faces(">Z")
        .workplane()
        # Draw both leg rectangles as pending wires using pushPoints
        .pushPoints([
            (-leg_x_offset, 0),
            ( leg_x_offset, 0),
        ])
        .rect(leg_length, leg_width)
        .extrude(leg_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997677/gpt_generated.stl")