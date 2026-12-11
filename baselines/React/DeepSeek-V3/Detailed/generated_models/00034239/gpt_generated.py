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
        # Create the base rectangular prism
        result = cq.Workplane("XY").box(1.5, 1.2, 0.15)
    
        # Add the central hole
        result = result.faces(">Z").workplane().circle(0.675/2).cutThruAll()
    
        # Calculate positions for side holes (0.033 units from edges)
        x_pos = (1.5/2) - 0.033 - (0.1968/2)
    
        # Add the two side holes
        result = (
            result.faces(">Z").workplane()
            .pushPoints([(-x_pos, 0), (x_pos, 0)])
            .circle(0.1968/2)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00034239/gpt_generated.stl')
