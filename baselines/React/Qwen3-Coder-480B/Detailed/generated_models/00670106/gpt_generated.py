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
        # Create a cylinder with diameter 1.5 and height 0.440903, oriented along X-axis
        diameter = 1.5
        height = 0.440903
        radius = diameter / 2
    
        # Create cylinder aligned with X-axis
        cylinder = cq.Solid.makeCylinder(radius, height, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
    
        # Return as Workplane
        return cq.Workplane("XY").newObject([cylinder])
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670106/gpt_generated.stl')
