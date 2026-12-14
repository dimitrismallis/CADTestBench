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
        # Rectangle parameters
        length = 40.0
        width = 20.0
        height = 5.0
        hole_diameter = 10.0
    
        # Create the rectangle (box)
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
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00000633/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00000633/gpt_generated.step')
