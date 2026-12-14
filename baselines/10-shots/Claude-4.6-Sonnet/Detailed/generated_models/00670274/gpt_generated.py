
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main dimensions
    length = 0.333015
    width = 0.908225
    height = 0.006055
    
    # Corner cutout dimensions
    cutout_size = 0.090822
    
    # Create the main rectangular box
    main_box = (
        cq.Workplane("XY")
        .box(length, width, height)
    )
    
    # Calculate corner positions (centered at origin)
    x_offset = (length / 2) - (cutout_size / 2)
    y_offset = (width / 2) - (cutout_size / 2)
    
    # Create corner cutouts at each of the four corners
    corners = [
        ( x_offset,  y_offset),
        (-x_offset,  y_offset),
        ( x_offset, -y_offset),
        (-x_offset, -y_offset),
    ]
    
    result = main_box
    for (cx, cy) in corners:
        cutout = (
            cq.Workplane("XY")
            .center(cx, cy)
            .box(cutout_size, cutout_size, height)
        )
        result = result.cut(cutout)
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670274/gpt_generated.stl")