
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Cylinder dimensions
    cyl_diameter = 0.02262
    cyl_radius = cyl_diameter / 2
    cyl_height = 0.75
    
    # Hole dimensions
    hole_diameter = 0.015476
    hole_radius = hole_diameter / 2
    
    # Hole positions along the cylinder axis (Z axis)
    # One hole near the top: 0.004167 from top edge
    # Two holes near the bottom: 0.123228 and 0.06399 from bottom edge
    
    # Cylinder centered at origin: Z from -cyl_height/2 to +cyl_height/2
    # Top edge at Z = +cyl_height/2
    # Bottom edge at Z = -cyl_height/2
    
    top_hole_z = cyl_height / 2 - 0.004167
    bottom_hole1_z = -cyl_height / 2 + 0.123228
    bottom_hole2_z = -cyl_height / 2 + 0.06399
    
    # Create the main cylinder
    cylinder = (
        cq.Workplane("XY")
        .cylinder(cyl_height, cyl_radius)
    )
    
    # Create holes through the cylinder (holes go through X direction)
    # Top hole
    top_hole = (
        cq.Workplane("YZ")
        .workplane(offset=-cyl_radius - 0.01)
        .center(0, top_hole_z)
        .circle(hole_radius)
        .extrude(cyl_diameter + 0.02)
    )
    
    # Bottom hole 1
    bottom_hole1 = (
        cq.Workplane("YZ")
        .workplane(offset=-cyl_radius - 0.01)
        .center(0, bottom_hole1_z)
        .circle(hole_radius)
        .extrude(cyl_diameter + 0.02)
    )
    
    # Bottom hole 2
    bottom_hole2 = (
        cq.Workplane("YZ")
        .workplane(offset=-cyl_radius - 0.01)
        .center(0, bottom_hole2_z)
        .circle(hole_radius)
        .extrude(cyl_diameter + 0.02)
    )
    
    # Subtract holes from cylinder
    result = (
        cylinder
        .cut(top_hole)
        .cut(bottom_hole1)
        .cut(bottom_hole2)
    )
    
    # Rotate 90 degrees around X axis so cylinder lies along Y axis
    # Then translate to position it properly
    result = (
        result
        .rotate((0, 0, 0), (1, 0, 0), 90)
        .translate((0, cyl_height / 2, cyl_radius))
    )
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00521230/gpt_generated.stl")