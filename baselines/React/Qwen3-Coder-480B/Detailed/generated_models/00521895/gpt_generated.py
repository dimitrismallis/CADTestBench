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
        length = 1.0
        width = 0.75
        height = 0.75
        cylinder_diameter = 0.5
        cylinder_radius = cylinder_diameter / 2.0
    
        # Create a rectangular prism by starting with a 2D rectangle and extruding
        result = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Create a hollow cylinder by making a hole through the center
        # The hole needs to be created on a workplane, so we select the top face and create a workplane
        result = result.faces(">Z").workplane().hole(cylinder_diameter, depth=height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00521895/gpt_generated.stl')
