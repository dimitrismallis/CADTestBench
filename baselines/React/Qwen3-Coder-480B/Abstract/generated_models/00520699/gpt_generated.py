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
        circle_diameter = 10
        circle_depth = 5
        rect_width = 2
        rect_height = 50
        rect_depth = 4
    
        # Create the circular bulb
        bulb = cq.Workplane("XY").circle(circle_diameter/2).extrude(circle_depth)
    
        # Add the rectangular stem on top of the bulb
        thermometer = (bulb.faces(">Z")  # Select top face of bulb
                      .workplane()       # Create workplane on top of bulb
                      .rect(rect_width, rect_height)  # Create rectangle centered on workplane
                      .extrude(rect_depth))  # Extrude rectangle upward
    
        return thermometer
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00520699/gpt_generated.stl')
