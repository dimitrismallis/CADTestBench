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
        cylinder_diameter = 50.0
        cylinder_height = 20.0
        central_hole_diameter = cylinder_diameter / 8.0  # 1/8th of cylinder diameter
        small_hole_diameter = 3.0
        small_hole_circle_radius = 15.0  # Radius of circle where small holes are placed
    
        # Create the main cylinder
        cylinder = cq.Workplane("XY").cylinder(cylinder_height, cylinder_diameter/2)
    
        # Create central hole through the cylinder
        result = cylinder.faces(">Z").workplane().hole(central_hole_diameter)
    
        # Create three small holes in triangular formation around the center
        # Calculate positions for the three holes (120 degrees apart)
        angles = [0, 120, 240]
        hole_positions = []
        for angle in angles:
            rad = math.radians(angle)
            x = small_hole_circle_radius * math.cos(rad)
            y = small_hole_circle_radius * math.sin(rad)
            hole_positions.append((x, y))
    
        # Add the three small holes one by one
        for pos in hole_positions:
            result = result.faces(">Z").workplane().pushPoints([pos]).hole(small_hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997300/gpt_generated.stl')
