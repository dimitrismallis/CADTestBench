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
        base_radius = 20
        base_height = 10
        hole_diameter = 3
        hole_spacing = 25  # Distance between hole centers
    
        # Create base cylinder
        result = cq.Workplane("XY").circle(base_radius).extrude(base_height)
    
        # Add four holes in a square pattern
        result = (result
                  .faces(">Z")  # Select top face
                  .workplane()  # Create workplane on top face
                  .rarray(hole_spacing, hole_spacing, 2, 2)  # 2x2 array
                  .hole(hole_diameter))  # Create holes
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00034243/gpt_generated.stl')
