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
        length = 0.21429
        width = 0.75
        height = 0.21429
        hole_diameter = 0.05371
        padding = 0.048699
    
        # Create the base rectangle
        result = cq.Workplane("XY").box(length, width, height)
    
        # Calculate hole positions along the length (X-axis)
        # Holes are positioned padding distance from each end
        hole_x1 = -length/2 + padding  # Near the -X end
        hole_x2 = length/2 - padding   # Near the +X end
    
        # Select top face and create workplane for hole placement
        # Place both holes at once using pushPoints
        result = (result.faces(">Z").workplane()
                  .pushPoints([(hole_x1, 0), (hole_x2, 0)])
                  .hole(hole_diameter))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00033624/gpt_generated.stl')
