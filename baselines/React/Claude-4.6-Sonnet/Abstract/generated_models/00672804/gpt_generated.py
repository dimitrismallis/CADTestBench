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
        square_size = 20.0    # 20mm square
        extrude_height = 2.0  # slight extrusion of 2mm
        hole_diameter = 1.0   # very small hole of 1mm diameter
    
        # Create the square plate and add a small center hole
        result = (
            cq.Workplane("XY")
            .rect(square_size, square_size)   # draw square sketch
            .extrude(extrude_height)           # slightly extrude it
            .faces(">Z")                       # select top face
            .workplane()                       # set workplane on top face
            .hole(hole_diameter)               # create small hole in center
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00672804/gpt_generated.stl')
