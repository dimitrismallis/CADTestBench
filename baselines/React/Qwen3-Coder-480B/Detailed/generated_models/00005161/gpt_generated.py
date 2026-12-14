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
        cyl1_diameter = 0.38527
        cyl1_height = 0.256849
    
        cyl2_diameter = 0.256849
        cyl2_height = 0.493151
    
        # Create the first cylinder
        result = cq.Workplane("XY").circle(cyl1_diameter/2).extrude(cyl1_height)
    
        # Move to the base of the first cylinder and create the second cylinder
        # The base of the first cylinder is at z=0, so we need to extrude downward
        result = result.faces("<Z").workplane().circle(cyl2_diameter/2).extrude(-cyl2_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00005161/gpt_generated.stl')
