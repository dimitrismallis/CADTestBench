
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Base rectangle
    base_w = 60.0   # X width
    base_d = 30.0   # Y depth
    base_h = 4.0    # Z height (slight extrusion)

    # Second rectangle: smaller on left/right only (X reduced), same depth
    step_in_x = 4.0           # reduction per side in X
    second_w = base_w - 2*step_in_x
    second_d = base_d
    second_h = 3.0

    # Trapezoid on top: "vertically opposite" (i.e., narrower at bottom, wider at top)
    trap_bottom_w = second_w
    trap_top_w = second_w + 6.0   # slightly longer than second rectangle
    trap_d = second_d
    trap_h = 6.0

    # --- Build model ---
    result = (
        cq.Workplane("XY")
        # 1) Base rectangle extruded
        .rect(base_w, base_d)
        .extrude(base_h)

        # 2) Second rectangle on top, reduced only on left/right (X)
        .faces(">Z").workplane()
        .rect(second_w, second_d)
        .extrude(second_h)

        # 3) Vertically opposite isosceles trapezoid on top (loft from smaller to larger)
        .faces(">Z").workplane()
        .rect(trap_bottom_w, trap_d)
        .workplane(offset=trap_h)
        .rect(trap_top_w, trap_d)
        .loft(combine=True)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00009843/gpt_generated.stl")