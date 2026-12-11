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
        # Main dimensions
        outer_width = 100
        outer_length = 50
        outer_height = 20
    
        # Create base rectangular block
        u_shape = cq.Workplane("XY").box(outer_width, outer_length, outer_height)
    
        # Create cutout (3/4 of outer_width, 2/3 of outer_length)
        cutout_width = outer_width * 0.75
        cutout_length = outer_length * 0.66
    
        # Cut out the center section to form U shape and add fillets
        u_shape = (u_shape.faces(">Z").workplane()
                   .rect(cutout_width, cutout_length)
                   .cutThruAll()
                   .edges("|Z")
                   .fillet(5))
    
        return u_shape
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00682073/gpt_generated.stl')
