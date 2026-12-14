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
        rect_length = 60  # X direction (left-right)
        rect_width = 30   # Y direction (front-back)
        rect_height = 8   # Z direction (thickness)
        hole_diameter = 10
        # Offset: slightly closer to left (-X), say 1/4 of the way from left edge
        hole_x = -rect_length/2 + rect_length*0.25
        hole_y = 0  # centered in Y
    
        # Create the base rectangle and extrude
        result = (
            cq.Workplane("XY")
            .rect(rect_length, rect_width)
            .extrude(rect_height)
        )
    
        # Add the hole, offset in X
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(hole_x, hole_y)
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670231/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670231/gpt_generated.step')
