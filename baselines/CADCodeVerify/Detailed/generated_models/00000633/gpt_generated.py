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
        length = 0.75
        width = 0.1875
        height = 0.00391
        hole_diameter = 0.12512
    
        # Create the block
        result = (
            cq.Workplane("XY")
            .box(length, width, height, centered=True)
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00000633/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00000633/gpt_generated.step')
