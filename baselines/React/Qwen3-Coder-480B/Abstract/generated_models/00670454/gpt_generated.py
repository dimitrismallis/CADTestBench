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
        width = 80
        height = 120
        thickness = 2
        hole_diameter = 6
    
        # Create the base rectangular object (like a page)
        result = cq.Workplane("XY").box(width, height, thickness)
    
        # Add two holes on the left side - one at top and one at bottom
        result = (result
                  .faces("<X")  # Select the left face
                  .workplane()  # Create workplane on the left face
                  .pushPoints([(-width/2 + 10, height/2 - 15), (-width/2 + 10, -height/2 + 15)])  # Push points for hole locations
                  .hole(hole_diameter))  # Create holes at those positions
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00670454/gpt_generated.stl')
