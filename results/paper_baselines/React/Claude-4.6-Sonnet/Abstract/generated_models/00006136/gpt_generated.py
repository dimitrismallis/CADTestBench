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
        # Define right triangle vertices
        # Right angle at origin (0,0), base along X-axis, height along Y-axis
        base = 40.0
        height = 30.0
        extrude_depth = 10.0
    
        # Create the right triangle profile using lineTo and close
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)       # base along X-axis
            .lineTo(0, height)     # hypotenuse from (base,0) to (0,height)
            .close()               # close back to origin (0,0) - the right angle vertex
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00006136/gpt_generated.stl')
