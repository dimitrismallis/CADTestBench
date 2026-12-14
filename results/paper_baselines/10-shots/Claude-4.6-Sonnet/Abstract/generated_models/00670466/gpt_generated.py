
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Isosceles triangle where the two base angles are close to 90 degrees
    # This means the triangle is very wide and flat (nearly right angles at the base)
    # Base angles close to 90° => apex angle close to 0° => very tall and narrow... 
    # Actually: sum of angles = 180°, base angles close to 90° means apex angle close to 0°
    # So the triangle is very wide relative to its height.
    
    # Let's define:
    # Base half-width = b, height = h
    # base angle = arctan(h / b), we want this close to 90°
    # So h >> b
    
    # Let's say base angles = 85 degrees
    base_angle_deg = 85.0
    base_angle_rad = math.radians(base_angle_deg)
    
    # Set a base half-width and compute height
    base_half = 10.0  # half of base length = 10mm, so base = 20mm
    height = base_half * math.tan(base_angle_rad)  # h = b * tan(angle)
    
    # Triangle vertices:
    # Bottom-left: (-base_half, 0)
    # Bottom-right: (base_half, 0)
    # Apex: (0, height)
    
    v1 = (-base_half, 0)
    v2 = (base_half, 0)
    v3 = (0, height)
    
    extrude_depth = 10.0  # 10mm extrusion depth
    
    result = (
        cq.Workplane("XY")
        .moveTo(v1[0], v1[1])
        .lineTo(v2[0], v2[1])
        .lineTo(v3[0], v3[1])
        .close()
        .extrude(extrude_depth)
    )
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00670466/gpt_generated.stl")