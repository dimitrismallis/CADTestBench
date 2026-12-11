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
        # Define trapezoid dimensions
        base_length = 0.495408
        top_length = 0.148743
        height = 0.233091
        extrusion_width = 0.744939
    
        # Calculate the angle of the trapezoid sides
        angle = math.degrees(math.atan(height / ((base_length - top_length)/2)))
    
        # Create trapezoid sketch with correct parameters
        trapezoid = (
            cq.Sketch()
            .trapezoid(base_length, height, angle)
            .reset()
        )
    
        # Create prism by extruding the trapezoid
        prism = cq.Workplane("XY").placeSketch(trapezoid).extrude(extrusion_width)
    
        return prism
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00985494/gpt_generated.stl')
