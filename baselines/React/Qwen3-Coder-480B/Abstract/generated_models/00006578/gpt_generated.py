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
        length = 100.0
        width = 50.0
        thickness = 5.0
        hole_diameter = 5.0
        hole_inset = 10.0  # Distance from corner to hole center
    
        # Create the base rectangle
        result = cq.Workplane("XY").box(length, width, thickness)
    
        # Move to the top face and create holes near each corner
        result = (result.faces(">Z").workplane()
                  .pushPoints([
                      (length/2 - hole_inset, width/2 - hole_inset),   # Top-right corner
                      (length/2 - hole_inset, -width/2 + hole_inset),  # Bottom-right corner
                      (-length/2 + hole_inset, width/2 - hole_inset),  # Top-left corner
                      (-length/2 + hole_inset, -width/2 + hole_inset)  # Bottom-left corner
                  ])
                  .hole(hole_diameter))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00006578/gpt_generated.stl')
