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
        diameter = 0.375
        radius = diameter / 2
        height = 0.691189
        arc_length = 0.208765
    
        # Calculate the angle corresponding to the arc length
        cut_angle = arc_length / radius
    
        # Create the base cylinder
        cylinder = cq.Workplane("XY").cylinder(height, radius)
    
        # Define the three points for the cutting plane:
        # Point 1: Starting point at base of cylinder (we'll use point at 0 degrees)
        p1 = (radius, 0, 0)
    
        # Point 2: Point at top of cylinder, offset by arc_length
        top_x = radius * math.cos(cut_angle)
        top_y = radius * math.sin(cut_angle)
        p2 = (top_x, top_y, height)
    
        # Point 3: Opposite side at base of cylinder (180 degrees)
        p3 = (-radius, 0, 0)
    
        # Create a large triangular prism that will cut the cylinder
        # We need to extend the triangle to ensure it cuts through the entire cylinder
    
        # Find the center point of the triangle to expand it
        center_x = (p1[0] + p2[0] + p3[0]) / 3
        center_y = (p1[1] + p2[1] + p3[1]) / 3
        center_z = (p1[2] + p2[2] + p3[2]) / 3
    
        # Scale the triangle to make it large enough to cut everything
        scale_factor = 5
        p1_large = (
            center_x + (p1[0] - center_x) * scale_factor,
            center_y + (p1[1] - center_y) * scale_factor,
            p1[2]
        )
        p2_large = (
            center_x + (p2[0] - center_x) * scale_factor,
            center_y + (p2[1] - center_y) * scale_factor,
            p2[2]
        )
        p3_large = (
            center_x + (p3[0] - center_x) * scale_factor,
            center_y + (p3[1] - center_y) * scale_factor,
            p3[2]
        )
    
        # Create the cutting tool as a triangular prism
        # First create the triangle
        triangle = cq.Workplane("XY").polyline([p1_large, p2_large, p3_large]).close()
    
        # Extrude it in Y direction to make a prism
        cutting_tool = triangle.extrude(radius * 4, both=True)
    
        # Cut the cylinder with the tool
        result = cylinder.cut(cutting_tool)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00036518/gpt_generated.stl')
