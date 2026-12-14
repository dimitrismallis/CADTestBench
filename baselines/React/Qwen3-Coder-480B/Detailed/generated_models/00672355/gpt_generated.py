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
        # Parameters
        circle_diameter = 0.95
        cylinder_height = 0.475
        rectangle_width = 0.76  # About 4/5 of circle diameter
        rectangle_length = 0.7
        rectangle_thickness = 0.0275  # Height of rectangle itself
        extrude_height = 0.2375  # Half of cylinder height
    
        # Create the base cylinder
        cylinder = cq.Workplane("XY").circle(circle_diameter/2).extrude(cylinder_height)
    
        # Add the rectangular extrusion on top
        result = (cylinder
                  .faces(">Z")  # Select top face
                  .workplane()  # Create workplane on top face
                  .rect(rectangle_width, rectangle_length)  # Draw rectangle
                  .extrude(extrude_height)  # Extrude upward
                  )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00672355/gpt_generated.stl')
