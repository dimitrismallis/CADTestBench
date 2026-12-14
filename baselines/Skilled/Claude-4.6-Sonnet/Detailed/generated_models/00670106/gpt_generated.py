
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Cylinder with diameter 1.5 (radius 0.75) and height 0.440903
    # Axis aligned with X-axis means we revolve/extrude along X
    # Use YZ plane as the base (normal is X-axis)
    
    radius = 1.5 / 2  # 0.75
    height = 0.440903
    
    # Create cylinder on YZ plane so its axis aligns with X-axis
    final_result = (
        cq.Workplane("YZ")
        .cylinder(height, radius)
    )
    
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670106/gpt_generated.stl")