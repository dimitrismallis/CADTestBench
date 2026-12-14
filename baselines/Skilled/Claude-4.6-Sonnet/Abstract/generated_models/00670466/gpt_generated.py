
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_width = 40.0       # width of the base
    height = 200.0          # tall height to make base angles close to 90°
    extrude_depth = 10.0    # extrusion depth

    # --- Isosceles triangle vertices ---
    # Base centered on X axis, apex at top
    half_base = base_width / 2.0

    # Vertices:
    # Bottom-left: (-half_base, 0)
    # Bottom-right: (+half_base, 0)
    # Apex: (0, height)

    # Base angles: arctan(height / half_base)
    # With height=200, half_base=20 → arctan(10) ≈ 84.3° (close to 90°)

    final_result = (
        cq.Workplane("XY")
        .moveTo(-half_base, 0)
        .lineTo(half_base, 0)
        .lineTo(0, height)
        .close()
        .extrude(extrude_depth)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670466/gpt_generated.stl")