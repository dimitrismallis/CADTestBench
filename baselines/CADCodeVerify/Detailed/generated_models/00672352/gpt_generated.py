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
        width = 0.375
        height = 0.015611
        hole_d = 0.09375
        pad = 0.015625
    
        # Create the base box (centered)
        result = cq.Workplane("XY").box(length, width, height)
    
        # Calculate hole center position (top right corner, from center)
        x_hole = (length / 2) - pad
        y_hole = (width / 2) - pad
    
        # Add the hole on the top face
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(x_hole, y_hole)
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00672352/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00672352/gpt_generated.step')
