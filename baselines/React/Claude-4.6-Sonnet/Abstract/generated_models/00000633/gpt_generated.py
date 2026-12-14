import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        length = 100.0   # rectangle length (mm)
        width  = 60.0    # rectangle width (mm)
        height = 10.0    # rectangle thickness (mm)
        hole_diameter = 30.0  # circular hole diameter (mm)
    
        # Create a rectangular box, then cut a circular hole through the center
        result = (
            cq.Workplane("XY")
            .box(length, width, height)
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00000633/gpt_generated.stl')
