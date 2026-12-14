
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_length = 0.333333
    rect_width = 0.066667
    rect_height = 0.083333
    
    cyl_radius = 0.022222
    cyl_height = 0.666667
    
    # Create the extruded rectangle centered at origin
    base = (
        cq.Workplane("XY")
        .box(rect_length, rect_width, rect_height)
    )
    
    # Position cylinder on one side of the rectangle, close to the edge
    # Place it near one end (along length) and centered in width
    # "Very close to the edge" along the length direction
    # Edge is at x = rect_length/2, place cylinder near there
    cyl_x = rect_length / 2 - cyl_radius  # close to the edge
    cyl_y = 0.0  # centered in width
    cyl_z_bottom = rect_height / 2  # top surface of rectangle
    
    cylinder = (
        cq.Workplane("XY")
        .workplane(offset=cyl_z_bottom)
        .center(cyl_x, cyl_y)
        .circle(cyl_radius)
        .extrude(cyl_height)
    )
    
    result = base.union(cylinder)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00009998/gpt_generated.stl")