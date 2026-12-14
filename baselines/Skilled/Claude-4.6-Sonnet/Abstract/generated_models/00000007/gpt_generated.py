
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create an extruded circle (cylinder)
    # Circle radius = 10 mm, extrusion height = 20 mm
    final_result = (
        cq.Workplane("XY")
        .circle(10)       # Draw a circle with radius 10 mm
        .extrude(20)      # Extrude it 20 mm along the Z axis
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00000007/gpt_generated.stl")