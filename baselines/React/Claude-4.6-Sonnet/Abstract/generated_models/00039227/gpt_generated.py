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
        cylinder_radius = 30
        cylinder_height = 20
        rect_width = 20
        rect_height = 10
    
        # Create the cylinder
        result = (
            cq.Workplane("XY")
            .cylinder(cylinder_height, cylinder_radius)
            # Select the top face and create a workplane
            .faces(">Z")
            .workplane()
            # Draw a rectangle in the center
            .rect(rect_width, rect_height)
            # Cut through the entire cylinder
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00039227/gpt_generated.stl')
