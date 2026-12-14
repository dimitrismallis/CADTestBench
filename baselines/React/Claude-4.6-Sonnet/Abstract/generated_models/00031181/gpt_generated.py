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
        width = 20.0    # width
        length = 40.0   # length = 2 * width
        height = 10.0   # extrusion height
    
        # Create a rectangle (length x width) on the XY plane and extrude it
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00031181/gpt_generated.stl')
