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
        # Parameters for the pipe
        length = 100.0    # Length of the pipe
        width = 20.0      # Outer width
        height = 20.0     # Outer height
        wall = 2.0        # Wall thickness
    
        # Create the outer box
        pipe = (
            cq.Workplane("XY")
            .box(length, width, height, centered=True)
            # Hollow out, open both ends (along X), so remove faces at >X and <X
            .faces(">X or <X").shell(-wall)
        )
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670259/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670259/gpt_generated.step')
