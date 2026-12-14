
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Table top dimensions
    top_length = 120
    top_width = 60
    top_thickness = 8

    # Leg dimensions
    leg_length = 20
    leg_width = 20
    leg_height = 50

    # Margin from the ends of the table top
    leg_margin = 10

    # Create the table top (the flat rectangular surface)
    table_top = (
        cq.Workplane("XY")
        .rect(top_length, top_width)
        .extrude(top_thickness)
    )

    # Calculate leg positions along the length (X axis)
    # Legs are placed symmetrically near each end
    leg_x_offset = (top_length / 2) - leg_margin - (leg_length / 2)

    # Left leg (negative X side)
    left_leg = (
        cq.Workplane("XY")
        .workplane(offset=top_thickness)
        .center(-leg_x_offset, 0)
        .rect(leg_length, leg_width)
        .extrude(leg_height)
    )

    # Right leg (positive X side)
    right_leg = (
        cq.Workplane("XY")
        .workplane(offset=top_thickness)
        .center(leg_x_offset, 0)
        .rect(leg_length, leg_width)
        .extrude(leg_height)
    )

    # Combine all parts
    result = table_top.union(left_leg).union(right_leg)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997677/gpt_generated.stl")