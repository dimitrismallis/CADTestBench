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
        square_size = 20.0   # mm, side length of the square
        thickness = 2.0      # mm, extrusion height
        hole_diameter = 0.5  # mm, very small hole
    
        # Create the square base
        result = (
            cq.Workplane("XY")
            .rect(square_size, square_size)
            .extrude(thickness)
        )
    
        # Add a small hole in the center of the top face
        result = (
            result
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00672804/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00672804/gpt_generated.step')
