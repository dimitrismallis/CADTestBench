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
        cylinder_radius = 10  # mm
        cylinder_height = 30  # mm
        cylinder_diameter = 2 * cylinder_radius
    
        # Calculate rectangle dimensions
        rect_width = (4/5) * cylinder_diameter  # 4/5 of diameter
        rect_height = (1/10) * rect_width       # 1/10 of rectangle width
        rect_extrude_height = cylinder_height / 2  # Half the cylinder height
    
        # Create the base cylinder
        cylinder = cq.Workplane("XY").circle(cylinder_radius).extrude(cylinder_height)
    
        # Add the thin rectangular protrusion on top
        result = (cylinder
                  .faces(">Z")  # Select top face
                  .workplane()  # Create workplane on top face
                  .rect(rect_width, rect_height)  # Draw centered rectangle
                  .extrude(rect_extrude_height)   # Extrude upward
                 )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00672355/gpt_generated.stl')
