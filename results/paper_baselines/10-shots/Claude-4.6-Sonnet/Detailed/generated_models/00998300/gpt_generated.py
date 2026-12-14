
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Vertical rectangle: 0.036m (X) x 0.0135m (Y), extruded 0.9m in Z
    vertical = (
        cq.Workplane("XY")
        .rect(0.036, 0.0135)
        .extrude(0.9)
    )

    # Horizontal rectangle: 0.24m (X) x 0.0135m (Y), extruded 0.036m in Z
    # Connected to vertical rectangle closer to the top, 0.15m below the top
    # So the horizontal bar sits at Z = 0.9 - 0.15 - 0.036/2 = 0.732 (center of extrusion)
    # The horizontal bar is extruded 0.036m in Z, starting at Z = 0.9 - 0.15 - 0.036 = 0.714
    # Center of horizontal bar in Z = 0.714 + 0.036/2 = 0.732

    horizontal_z_bottom = 0.9 - 0.15 - 0.036
    horizontal_z_center = horizontal_z_bottom + 0.036 / 2.0

    horizontal = (
        cq.Workplane("XY")
        .workplane(offset=horizontal_z_bottom)
        .rect(0.24, 0.0135)
        .extrude(0.036)
    )

    result = vertical.union(horizontal)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00998300/gpt_generated.stl")