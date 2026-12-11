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
        outer_size = 40
        inner_size = 32
        thickness = 2
    
        # Outer square frame
        frame = cq.Workplane("XY").box(outer_size, outer_size, thickness, centered=True)
        # Cut inner square hole
        frame = frame.cut(
            cq.Workplane("XY").box(inner_size, inner_size, thickness + 1, centered=True)
        )
        return frame
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00038614/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00038614/gpt_generated.step')
