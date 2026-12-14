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
        cylinder_diameter = 1.27949
        cylinder_radius = cylinder_diameter / 2
        rect_length = 0.787604
        rect_width = 0.506095
        cylinder_height = 1.0  # Default height since not specified
    
        # Create cylinder
        cylinder = cq.Workplane("XY").cylinder(cylinder_height, cylinder_radius)
    
        # Create rectangular hole through the center
        result = (cylinder
                  .faces(">Z")  # Select top face
                  .workplane()  # Create workplane on top face
                  .rect(rect_length, rect_width)  # Draw rectangle at center
                  .cutThruAll())  # Cut through entire cylinder
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00039227/gpt_generated.stl')
