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
        length = 1.5
        width = 1.02857
        height = 0.17143
        hole_d = 0.095635
        inset_x = 0.263507  # along length
        inset_y = 0.219429  # along width
    
        # Create the base box
        result = (
            cq.Workplane("XY")
            .box(length, width, height)
            # Select the top face and create a workplane on it
            .faces(">Z").workplane()
            # Construction rectangle for hole positions
            .rect(length - 2*inset_x, width - 2*inset_y, forConstruction=True)
            .vertices()
            .hole(hole_d)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00006578/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00006578/gpt_generated.step')
