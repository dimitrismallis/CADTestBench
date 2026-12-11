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
        # Main dimensions
        main_diameter = 40  # mm
        main_height = 10    # mm
        center_hole_diameter = main_diameter / 8
        small_hole_diameter = center_hole_diameter / 2
    
        # Create main cylinder
        result = cq.Workplane("XY").cylinder(main_height, main_diameter/2)
    
        # Add center hole
        result = result.faces(">Z").workplane().hole(center_hole_diameter)
    
        # Calculate positions for three small holes in triangular pattern
        triangle_radius = main_diameter / 4  # Distance from center to small holes
        angles = [0, 120, 240]  # 3 angles at 120° intervals
        points = [
            (triangle_radius * math.cos(math.radians(angle)),
             triangle_radius * math.sin(math.radians(angle)))
            for angle in angles
        ]
    
        # Add three small holes
        result = result.faces(">Z").workplane().pushPoints(points).hole(small_hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997300/gpt_generated.stl')
