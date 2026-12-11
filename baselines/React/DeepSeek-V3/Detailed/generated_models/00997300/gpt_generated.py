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
        # Main cylinder dimensions
        cylinder_height = 0.375
        cylinder_diameter = 1.5
        cylinder_radius = cylinder_diameter / 2
    
        # Hole dimensions
        center_hole_diameter = 0.1875
        small_hole_diameter = 0.1125
        small_hole_offset = 0.24375
    
        # Create main cylinder
        result = cq.Workplane("XY").cylinder(cylinder_height, cylinder_radius)
    
        # Add central hole
        result = result.faces(">Z").workplane().hole(center_hole_diameter)
    
        # Add three small holes in triangular pattern
        for angle in [0, 120, 240]:
            x = small_hole_offset * math.cos(math.radians(angle))
            y = small_hole_offset * math.sin(math.radians(angle))
            result = result.faces(">Z").workplane().pushPoints([(x, y)]).hole(small_hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997300/gpt_generated.stl')
