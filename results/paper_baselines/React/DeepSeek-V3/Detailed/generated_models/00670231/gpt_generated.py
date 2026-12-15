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
        # Create the base rectangle
        result = cq.Workplane("XY").box(0.9, 1.5, 0.75)
    
        # Add offset hole on top face
        result = (result.faces(">Z").workplane()
                  .center(-0.075, 0)  # Offset 0.075 units left (negative X)
                  .hole(0.45))  # Diameter 0.45 units
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00670231/gpt_generated.stl')
