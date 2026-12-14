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
        length = 50
        width = 30
        height = 10
        hole_diameter = 5
        hole_offset = 10  # from edge
        hole_spacing = width/4  # evenly spaced
    
        # Create base rectangular box with chamfered edges
        result = (
            cq.Workplane("XY")
            .box(length, width, height)
            .edges("|Z").chamfer(1)  # chamfer vertical edges
            .faces(">Z").workplane()  # Select top face
            .center(length/2 - hole_offset, 0)  # Move origin to hole starting position
            .rarray(1, hole_spacing, 1, 3)  # 3 holes spaced equally
            .hole(hole_diameter)  # create holes
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997373/gpt_generated.stl')
