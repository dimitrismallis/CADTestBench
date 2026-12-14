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
        diameter = 1.27949
        radius = diameter / 2
        rect_length = 0.787604
        rect_width = 0.506095
    
        # Use a reasonable height for the cylinder
        # Since no height is specified, use the diameter as height
        height = diameter
    
        # Create the cylinder
        cylinder = cq.Workplane("XY").cylinder(height, radius)
    
        # Cut a rectangular slot through the center of the cylinder
        result = (
            cylinder
            .faces(">Z")
            .workplane()
            .rect(rect_length, rect_width)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00039227/gpt_generated.stl')
