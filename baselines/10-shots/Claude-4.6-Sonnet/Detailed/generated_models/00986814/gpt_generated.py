
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 0.25
    width = 0.75
    height = 0.02
    
    cyl_diameter = 0.07
    cyl_radius = cyl_diameter / 2
    cyl_height = 0.04
    
    # Create the base rectangle (box)
    base = (
        cq.Workplane("XY")
        .box(length, width, height, centered=True)
    )
    
    # Place two small cylinders on one end of the rectangle
    # The rectangle is centered at origin, so one end is at y = -width/2
    # Place cylinders near that end, side by side along the X axis
    # Cylinders are centered at z = height/2 (top face of base) + cyl_height/2
    
    # X positions: side by side, separated by cyl_diameter
    x1 = -cyl_radius - 0.005  # slight gap between them
    x2 =  cyl_radius + 0.005
    
    # Y position: near one end of the rectangle
    y_pos = -width / 2 + cyl_radius + 0.01
    
    # Z position: cylinders sit on top of the base
    z_pos = height / 2 + cyl_height / 2
    
    cyl1 = (
        cq.Workplane("XY")
        .center(x1, y_pos)
        .workplane(offset=height / 2)
        .circle(cyl_radius)
        .extrude(cyl_height)
    )
    
    cyl2 = (
        cq.Workplane("XY")
        .center(x2, y_pos)
        .workplane(offset=height / 2)
        .circle(cyl_radius)
        .extrude(cyl_height)
    )
    
    result = base.union(cyl1).union(cyl2)
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00986814/gpt_generated.stl")