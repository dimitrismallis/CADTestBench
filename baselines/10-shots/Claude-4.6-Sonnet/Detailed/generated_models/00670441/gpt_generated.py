
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Regular octagon with side length 1.00328
    side = 1.00328
    # Circumradius of regular octagon: R = s / (2 * sin(pi/8))
    R = side / (2 * math.sin(math.pi / 8))
    
    # CadQuery polygon takes number of sides and the diameter of circumscribed circle
    diameter = 2 * R
    
    # Create the octagon and extrude
    result = (
        cq.Workplane("XY")
        .polygon(8, diameter)
        .extrude(0.271665)
    )
    
    # Rotate 22.4 degrees around Z-axis
    result = result.rotate((0, 0, 0), (0, 0, 1), 22.4)
    
    # Rotate -90 degrees around X-axis
    result = result.rotate((0, 0, 0), (1, 0, 0), -90)
    
    # Translate to (-0.176576, 0, 0.286546)
    result = result.translate((-0.176576, 0, 0.286546))
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670441/gpt_generated.stl")