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
        length = 0.74999
        width = 0.73843
        height = 0.11078
        fillet_radius = 0.038
    
        # Create a rectangle, extrude, then fillet the vertical edges
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
            .edges("|Z")  # Select vertical edges
            .fillet(fillet_radius)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00521969/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00521969/gpt_generated.step')
