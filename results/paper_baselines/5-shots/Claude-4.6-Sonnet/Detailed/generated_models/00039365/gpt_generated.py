
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define parallelogram points
    p1 = (0.6147, 0)
    p2 = (1.500795, 0)
    p3 = (0.886095, 0.354438)
    p4 = (0, 0.354438)
    
    height = 0.425326
    
    # Create the parallelogram by making a wire from the four points
    parallelogram = (
        cq.Workplane("XY")
        .moveTo(p1[0], p1[1])
        .lineTo(p2[0], p2[1])
        .lineTo(p3[0], p3[1])
        .lineTo(p4[0], p4[1])
        .close()
        .extrude(height)
    )
    
    # Calculate the center of the parallelogram for placing the square hole
    # Center X: average of all x coordinates
    cx = (p1[0] + p2[0] + p3[0] + p4[0]) / 4
    # Center Y: average of all y coordinates
    cy = (p1[1] + p2[1] + p3[1] + p4[1]) / 4
    
    # Square hole dimensions
    sq_w = 0.306589
    sq_h = 0.25874
    
    # Cut the square hole through the entire height
    result = (
        parallelogram
        .faces(">Z")
        .workplane()
        .moveTo(cx, cy)
        .rect(sq_w, sq_h)
        .cutThruAll()
    )
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00039365/gpt_generated.stl")