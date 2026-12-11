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
        height = 0.75
        diameter = 0.419231
        radius = diameter / 2
    
        # Circle positions
        pos1 = (-0.09259, -0.022198)
        pos2 = (0.082574, 0.01872)
    
        # Create first cylinder
        cyl1 = cq.Workplane("XY").center(pos1[0], pos1[1]).circle(radius).extrude(height)
    
        # Create second cylinder
        cyl2 = cq.Workplane("XY").center(pos2[0], pos2[1]).circle(radius).extrude(height)
    
        # Combine both cylinders
        result = cyl1.union(cyl2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00671938/gpt_generated.stl')
