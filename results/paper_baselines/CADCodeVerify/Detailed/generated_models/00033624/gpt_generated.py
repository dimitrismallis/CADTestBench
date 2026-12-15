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
        length = 0.21429
        width = 0.75
        height = 0.21429
        hole_d = 0.05371
        edge_pad = 0.048699
    
        # Calculate hole positions along X (length)
        x1 = -length/2 + edge_pad
        x2 =  length/2 - edge_pad
        y = 0  # centered along width
    
        # Create the base rectangle
        result = (
            cq.Workplane("XY")
            .box(length, width, height)
            .faces(">Z")
            .workplane()
            .pushPoints([(x1, y), (x2, y)])
            .hole(hole_d)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00033624/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00033624/gpt_generated.step')
