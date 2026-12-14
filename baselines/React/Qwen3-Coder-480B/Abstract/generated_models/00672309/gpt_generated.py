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
        cylinder_radius = 10
        cylinder_height = 5
        hole_radius = 5  # Half of the cylinder radius
        square_size = 4
    
        # Create the main cylinder
        result = cq.Workplane("XY").circle(cylinder_radius).extrude(cylinder_height)
    
        # Create the central hole by cutting a smaller cylinder
        result = result.faces(">Z").workplane().circle(hole_radius).cutThruAll()
    
        # Create a square connected to the outer edge and cut it through
        # Position the square so it's tangent to the outer edge of the cylinder
        square_x_position = cylinder_radius - (square_size / 2)
    
        result = result.faces(">Z").workplane().center(square_x_position, 0).rect(square_size, square_size).cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00672309/gpt_generated.stl')
