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
        length = 1.09115
        width = 1.5
        height = 0.361568
    
        cyl_diameter = 0.427203
        cyl_height = 0.271176
    
        # Create the rectangular block
        block = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
        )
    
        # On the top face, center workplane, sketch circle, extrude cylinder
        result = (
            block
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(cyl_diameter / 2)
            .extrude(cyl_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00681754/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00681754/gpt_generated.step')
