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
        # Create the rectangular base
        rect_length = 0.333333
        rect_width = 0.066667
        rect_height = 0.083333
    
        # Create cylinder parameters
        cyl_radius = 0.022222  # ~1/3 of width
        cyl_height = 0.666667
    
        # Calculate cylinder position (near edge of rectangle)
        cyl_x_offset = (rect_length/2) - cyl_radius
    
        # Build the model
        result = (
            cq.Workplane("XY")
            .box(rect_length, rect_width, rect_height)
            .faces(">Z")
            .workplane()
            .moveTo(cyl_x_offset, 0)  # Position near edge
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00009998/gpt_generated.stl')
