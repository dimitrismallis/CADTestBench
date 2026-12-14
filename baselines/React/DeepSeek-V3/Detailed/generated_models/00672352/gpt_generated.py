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
        # Define dimensions
        length = 0.75
        width = 0.375
        height = 0.015611
        hole_diameter = 0.09375
        padding = 0.015625
    
        # Create the base rectangle
        result = cq.Workplane("XY").box(length, width, height)
    
        # Calculate hole position (top right corner with padding)
        hole_x = (length/2) - padding - (hole_diameter/2)
        hole_y = (width/2) - padding - (hole_diameter/2)
    
        # Add hole in top right corner
        result = (result.faces(">Z").workplane()
                  .moveTo(hole_x, hole_y)
                  .hole(hole_diameter))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00672352/gpt_generated.stl')
