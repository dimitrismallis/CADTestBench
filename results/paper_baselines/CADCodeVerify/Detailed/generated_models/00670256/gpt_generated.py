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
        outer_length = 0.1875
        outer_width = 0.1875
        height = 0.75
        padding = 0.014063
    
        # Inner dimensions
        inner_length = outer_length - 2 * padding
        inner_width = outer_width - 2 * padding
    
        # Create outer box
        pipe = (
            cq.Workplane("XY")
            .box(outer_length, outer_width, height, centered=True)
            # Hollow out the inside, leaving a wall of 'padding' on all sides
            .faces(">Z")
            .workplane()
            .rect(inner_length, inner_width)
            .cutBlind(-height)
        )
    
        # Rotate 90 degrees around the x-axis
        pipe = pipe.rotate((0,0,0), (1,0,0), 90)
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670256/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670256/gpt_generated.step')
