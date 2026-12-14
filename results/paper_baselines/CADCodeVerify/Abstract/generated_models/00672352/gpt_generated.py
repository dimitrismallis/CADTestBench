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
        rect_length = 40
        rect_width = 20
        thickness = 3
        hole_diameter = 3
        margin = 2  # distance from edges to hole center
    
        # Create the base rectangle and extrude
        result = (
            cq.Workplane("XY")
            .rect(rect_length, rect_width)
            .extrude(thickness)
        )
    
        # Place a hole in the top right corner (on the top face)
        # The top right corner is at (rect_length/2, rect_width/2)
        hole_x = rect_length / 2 - margin
        hole_y = rect_width / 2 - margin
    
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(hole_x, hole_y)
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00672352/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00672352/gpt_generated.step')
