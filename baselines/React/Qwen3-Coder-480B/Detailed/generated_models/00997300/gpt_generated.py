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
        cylinder_height = 0.375
        cylinder_diameter = 1.5
        cylinder_radius = cylinder_diameter / 2
    
        central_hole_diameter = 0.1875
        central_hole_radius = central_hole_diameter / 2
    
        small_hole_diameter = 0.1125
        small_hole_radius = small_hole_diameter / 2
    
        small_hole_offset = 0.24375
    
        # Create the main cylinder
        result = cq.Workplane("XY").cylinder(cylinder_height, cylinder_radius)
    
        # Create central hole through entire cylinder
        result = result.faces(">Z").workplane().hole(central_hole_diameter)
    
        # Calculate positions for three small holes in triangular formation
        angles = [0, 120, 240]  # degrees
        hole_positions = []
        for angle in angles:
            rad = math.radians(angle)
            x = small_hole_offset * math.cos(rad)
            y = small_hole_offset * math.sin(rad)
            hole_positions.append((x, y))
    
        # Add the three small holes through entire cylinder
        result = result.faces(">Z").workplane().pushPoints(hole_positions).hole(small_hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997300/gpt_generated.stl')
