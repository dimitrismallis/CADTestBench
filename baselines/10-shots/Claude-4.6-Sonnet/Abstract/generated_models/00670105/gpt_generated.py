
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define a pentagon where the lower part is rectangular (flat bottom)
    # This is a regular pentagon oriented with a flat edge at the bottom
    
    # For a regular pentagon with a flat bottom:
    # We place it so one edge is horizontal at the bottom
    # Circumradius R, with flat bottom means we rotate by 180 degrees from standard
    
    R = 30  # circumradius in mm
    
    # A regular pentagon has 5 vertices equally spaced at 72 degrees apart
    # To get a flat bottom, we start with the bottom-left vertex
    # Rotate so that the bottom edge is horizontal
    # Standard orientation: one vertex pointing up (top), flat bottom
    # Angle offset: -90 + 36 = -54 degrees to get flat bottom
    
    num_sides = 5
    angle_offset = -90 + 36  # degrees, so bottom edge is flat
    
    vertices = []
    for i in range(num_sides):
        angle_deg = angle_offset + i * (360 / num_sides)
        angle_rad = math.radians(angle_deg)
        x = R * math.cos(angle_rad)
        y = R * math.sin(angle_rad)
        vertices.append((x, y))
    
    # Shift vertices so the bottom is at y=0 (making lower part rectangular/flat)
    min_y = min(v[1] for v in vertices)
    vertices = [(x, y - min_y) for x, y in vertices]
    
    # Build the pentagon profile using a closed polyline
    result = (
        cq.Workplane("XY")
        .polyline(vertices)
        .close()
        .extrude(50)  # Extrude 50mm to create the pentagonal prism
    )
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00670105/gpt_generated.stl")