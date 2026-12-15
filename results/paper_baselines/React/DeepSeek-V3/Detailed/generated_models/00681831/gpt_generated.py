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
        diameter = 0.955953
        width = 0.295686
        trapezoid_base = 0.163062
        offset = 0.698688
    
        # Calculate trapezoid height (difference between diameter and offset)
        trapezoid_height = diameter - offset
    
        # Create the base cylinder
        cylinder = cq.Workplane("XY").circle(diameter/2).extrude(width)
    
        # Cut trapezoidal shape from the top
        cylinder = cylinder.faces(">Z").workplane()\
                          .rect(trapezoid_base, trapezoid_height, centered=True)\
                          .translate((0, diameter/2 - trapezoid_height/2))\
                          .cutThruAll()
    
        # Translate as specified
        cylinder = cylinder.translate((0, width/2, -0.272116))
    
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00681831/gpt_generated.stl')
