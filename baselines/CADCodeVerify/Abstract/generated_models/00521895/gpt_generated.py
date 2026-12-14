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
        rect_length = 60
        rect_width = 40
        rect_height = 10
        hole_radius = 8
    
        # Create the extruded rectangle (box)
        result = (
            cq.Workplane("XY")
            .rect(rect_length, rect_width)
            .extrude(rect_height)
        )
    
        # Cut a hollow cylinder (through-hole) in the center
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .hole(hole_radius * 2)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00521895/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00521895/gpt_generated.step')
