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
        length = 80.0
        width = 50.0
        height = 5.0
        hole_diameter = 5.0
        margin = 10.0  # distance from edge to hole center
    
        # Create the rectangular plate with four corner holes
        result = (
            cq.Workplane("XY")
            .box(length, width, height)
            .faces(">Z")
            .workplane()
            .rect(length - 2 * margin, width - 2 * margin, forConstruction=True)
            .vertices()
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00006578/gpt_generated.stl')
