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
        # Define parameters
        outer_diameter = 0.503822
        outer_radius = outer_diameter / 2
        height = 0.75
    
        inner_diameter = 0.426316
        inner_radius = inner_diameter / 2
        inner_depth = 0.710526
    
        rod_diameter = 0.05921
        rod_radius = rod_diameter / 2
        rod_length = 0.631579
        rod_margin_from_top = 0.049342
        rod_z_position = height - rod_margin_from_top  # Position from bottom
    
        # Create outer cylinder
        bucket = cq.Workplane("XY").circle(outer_radius).extrude(height)
    
        # Create inner hollow (negative extrusion from top face)
        bucket = bucket.faces(">Z").workplane().circle(inner_radius).cutBlind(-inner_depth)
    
        # Create horizontal rod passing through the sides of the cylinder
        # Define the rod as a cylinder in the X direction at the correct height
        # Start point and end point of the rod
        half_rod_length = rod_length / 2
        rod_start_x = -half_rod_length
        rod_end_x = half_rod_length
    
        # Create a workplane at the correct Z height
        rod_workplane = cq.Workplane("XY").workplane(offset=rod_z_position)
    
        # Create the rod as a cylinder extending in X direction
        rod = rod_workplane.center(0, 0).circle(rod_radius).extrude(rod_length, both=False)
    
        # Combine bucket and rod
        result = bucket.add(rod)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997428/gpt_generated.stl')
