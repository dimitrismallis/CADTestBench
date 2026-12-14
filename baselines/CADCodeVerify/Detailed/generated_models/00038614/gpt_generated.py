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
        outer_length = 1.5
        outer_width = 1.5
        padding = 0.17649
        height = 0.00265
    
        # Calculate inner square size
        inner_length = outer_length - 2 * padding
        inner_width = outer_width - 2 * padding
    
        # Create the outer square
        frame = (
            cq.Workplane("XY")
            .rect(outer_length, outer_width)
            .rect(inner_length, inner_width)
            .extrude(height)
        )
        return frame
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00038614/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00038614/gpt_generated.step')
