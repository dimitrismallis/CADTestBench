import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Cylinder parameters
        cylinder_diameter = 0.02262
        cylinder_radius = cylinder_diameter / 2
        cylinder_height = 0.75
    
        # Hole parameters
        hole_diameter = 0.015476
        hole_radius = hole_diameter / 2
    
        # Create the cylinder
        cylinder = cq.Workplane("XY").cylinder(cylinder_height, cylinder_radius)
    
        # Hole positions (axial positions from bottom)
        hole1_height = 0.75 - 0.004167  # Near top (0.004167 from top)
        hole2_height = 0.123228  # Near bottom (0.123228 from bottom)
        hole3_height = 0.06399   # Near bottom (0.06399 from bottom)
    
        # Radial position for holes (placing them near the outer edge)
        radial_position = cylinder_radius * 0.8  # 80% of the way to the edge
    
        # Add holes using cutBlind operation
        # Hole 1 (near top)
        hole1_z_offset = hole1_height - cylinder_height/2  # Convert to local coordinate system
        cylinder = cylinder.workplane(offset=hole1_z_offset).center(radial_position, 0).hole(hole_diameter)
    
        # Hole 2 (near bottom)
        hole2_z_offset = hole2_height - cylinder_height/2
        angle2 = 120  # degrees
        x2 = radial_position * math.cos(math.radians(angle2))
        y2 = radial_position * math.sin(math.radians(angle2))
        cylinder = cylinder.workplane(offset=hole2_z_offset).center(x2, y2).hole(hole_diameter)
    
        # Hole 3 (near bottom)
        hole3_z_offset = hole3_height - cylinder_height/2
        angle3 = 240  # degrees
        x3 = radial_position * math.cos(math.radians(angle3))
        y3 = radial_position * math.sin(math.radians(angle3))
        cylinder = cylinder.workplane(offset=hole3_z_offset).center(x3, y3).hole(hole_diameter)
    
        # Apply rotation for proper orientation (rotating 90 degrees around Y axis to make it horizontal)
        cylinder = cylinder.rotate((0, 0, 0), (0, 1, 0), 90)
    
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00521230/gpt_generated.stl')
