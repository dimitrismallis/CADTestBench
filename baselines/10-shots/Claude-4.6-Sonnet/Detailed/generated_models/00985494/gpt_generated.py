
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Trapezoid dimensions
    base_length = 0.495408
    top_length = 0.148743
    trap_height = 0.233091
    extrude_width = 0.744939

    # Calculate x offsets for the trapezoid vertices
    # The trapezoid is centered (symmetric about Y axis)
    half_base = base_length / 2
    half_top = top_length / 2

    # Define trapezoid vertices (centered at origin in XY plane)
    # Bottom edge at y = -trap_height/2, top edge at y = +trap_height/2
    pts = [
        (-half_base, -trap_height / 2),
        ( half_base, -trap_height / 2),
        ( half_top,   trap_height / 2),
        (-half_top,   trap_height / 2),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_width)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00985494/gpt_generated.stl")