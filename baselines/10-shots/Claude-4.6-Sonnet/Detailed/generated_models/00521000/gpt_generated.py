
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    height = 0.010714
    outer_diameter = 1.5
    outer_radius = outer_diameter / 2  # 0.75
    
    wall_thickness = 0.171429  # (outer_diameter - inner_diameter) / 2
    inner_diameter = outer_diameter - 0.342858  # 1.157142
    inner_radius = inner_diameter / 2
    
    # Radius at which hole centers are placed
    # outer_radius - wall_thickness/2 = midpoint of the ring wall
    hole_center_radius = outer_radius - (outer_diameter - inner_diameter) / 4
    # = 0.75 - 0.171429/2 = 0.75 - 0.0857145 = 0.6642855
    
    # Hole dimensions
    hole_diameter = 0.105429
    hole_radius = hole_diameter / 2
    
    # Create the ring (annulus)
    ring = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )
    
    # Create three holes in triangular formation (120 degrees apart)
    # Place holes at angles 0, 120, 240 degrees
    angles = [0, 120, 240]
    
    for angle in angles:
        angle_rad = math.radians(angle)
        x = hole_center_radius * math.cos(angle_rad)
        y = hole_center_radius * math.sin(angle_rad)
        
        hole = (
            cq.Workplane("XY")
            .center(x, y)
            .circle(hole_radius)
            .extrude(height)
        )
        ring = ring.cut(hole)
    
    # Rotate by -90 degrees around Z-axis
    result = ring.rotate((0, 0, 0), (0, 0, 1), -90)
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00521000/gpt_generated.stl")